"""
SmartType - Autocomplete Code Editor
Year-End Inquiry Project | Computer Programming 12
"""

import tkinter as tk
from tkinter import font as tkfont
from trie import Trie
from keywords import PYTHON_KEYWORDS, SNIPPETS


class AutocompleteEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("SmartType — Autocomplete Editor")
        self.root.geometry("1100x720")
        self.root.configure(bg="#0d1117")
        self.root.minsize(800, 560)

        # --- State ---
        self.trie = Trie()
        self.suggestion_index = 0
        self.suggestions = []
        self.popup_visible = False
        self.typed_words = []       # words user has typed (for learning)
        self.word_freq = {}         # frequency of typed words

        # Load built-in keywords into trie
        for word in PYTHON_KEYWORDS:
            self.trie.insert(word)

        self._build_ui()
        self._bind_keys()
        self._update_stats()

    # ------------------------------------------------------------------ UI --
    def _build_ui(self):
        # ── Top bar ──────────────────────────────────────────────────────────
        topbar = tk.Frame(self.root, bg="#161b22", height=48)
        topbar.pack(fill=tk.X, side=tk.TOP)
        topbar.pack_propagate(False)

        tk.Label(
            topbar, text="⌨  SmartType", font=("Courier New", 14, "bold"),
            bg="#161b22", fg="#58a6ff", padx=16
        ).pack(side=tk.LEFT, pady=10)

        self.status_label = tk.Label(
            topbar, text="", font=("Courier New", 10),
            bg="#161b22", fg="#8b949e", padx=16
        )
        self.status_label.pack(side=tk.RIGHT, pady=10)

        self.lang_label = tk.Label(
            topbar, text="Python  •  UTF-8", font=("Courier New", 10),
            bg="#161b22", fg="#8b949e", padx=12
        )
        self.lang_label.pack(side=tk.RIGHT, pady=10)

        # ── Main pane ─────────────────────────────────────────────────────────
        main = tk.Frame(self.root, bg="#0d1117")
        main.pack(fill=tk.BOTH, expand=True)

        # ── Left sidebar (stats) ──────────────────────────────────────────────
        sidebar = tk.Frame(main, bg="#161b22", width=180)
        sidebar.pack(fill=tk.Y, side=tk.LEFT)
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="SESSION", font=("Courier New", 9, "bold"),
            bg="#161b22", fg="#3d444d", pady=12, padx=14, anchor="w"
        ).pack(fill=tk.X)

        self.stat_words = self._stat_row(sidebar, "Words typed", "0")
        self.stat_accepted = self._stat_row(sidebar, "Accepted", "0")
        self.stat_keystrokes = self._stat_row(sidebar, "Keystrokes saved", "0")
        self.stat_unique = self._stat_row(sidebar, "Unique words", "0")

        tk.Frame(sidebar, bg="#21262d", height=1).pack(fill=tk.X, padx=14, pady=8)

        tk.Label(
            sidebar, text="SNIPPETS", font=("Courier New", 9, "bold"),
            bg="#161b22", fg="#3d444d", pady=4, padx=14, anchor="w"
        ).pack(fill=tk.X)

        for snip_name, snip_code in list(SNIPPETS.items())[:6]:
            self._snippet_btn(sidebar, snip_name, snip_code)

        tk.Frame(sidebar, bg="#21262d", height=1).pack(fill=tk.X, padx=14, pady=8)

        tk.Label(
            sidebar, text="CONTROLS", font=("Courier New", 9, "bold"),
            bg="#161b22", fg="#3d444d", pady=4, padx=14, anchor="w"
        ).pack(fill=tk.X)

        help_text = (
            "↑ ↓   navigate\n"
            "Tab   accept\n"
            "Esc   dismiss\n"
            "Enter  newline"
        )
        tk.Label(
            sidebar, text=help_text, font=("Courier New", 9),
            bg="#161b22", fg="#8b949e", padx=14, pady=6,
            justify=tk.LEFT, anchor="w"
        ).pack(fill=tk.X)

        # ── Editor area ───────────────────────────────────────────────────────
        editor_frame = tk.Frame(main, bg="#0d1117")
        editor_frame.pack(fill=tk.BOTH, expand=True)

        # Line numbers
        self.line_frame = tk.Frame(editor_frame, bg="#161b22", width=46)
        self.line_frame.pack(fill=tk.Y, side=tk.LEFT)
        self.line_frame.pack_propagate(False)

        self.line_numbers = tk.Text(
            self.line_frame,
            width=4, state=tk.DISABLED,
            bg="#161b22", fg="#3d444d",
            font=("Courier New", 13),
            relief=tk.FLAT, border=0,
            padx=6, pady=12,
            selectbackground="#161b22",
            cursor="arrow"
        )
        self.line_numbers.pack(fill=tk.BOTH, expand=True)

        # Editor
        self.editor = tk.Text(
            editor_frame,
            font=("Courier New", 13),
            bg="#0d1117", fg="#e6edf3",
            insertbackground="#58a6ff",
            selectbackground="#264f78",
            relief=tk.FLAT, border=0,
            padx=16, pady=12,
            undo=True,
            wrap=tk.NONE,
            tabs=("28",),
        )
        self.editor.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        # Horizontal scrollbar
        hscroll = tk.Scrollbar(editor_frame, orient=tk.HORIZONTAL, command=self.editor.xview)
        self.editor.configure(xscrollcommand=hscroll.set)

        # Vertical scrollbar (synced with line numbers)
        vscroll = tk.Scrollbar(editor_frame, orient=tk.VERTICAL)
        vscroll.pack(fill=tk.Y, side=tk.RIGHT)
        self.editor.configure(yscrollcommand=self._on_yscroll)
        vscroll.configure(command=self._on_vscroll)
        self._vscroll = vscroll

        # Syntax highlighting tags
        self.editor.tag_configure("keyword", foreground="#ff7b72")
        self.editor.tag_configure("string",  foreground="#a5d6ff")
        self.editor.tag_configure("comment", foreground="#8b949e", font=("Courier New", 13, "italic"))
        self.editor.tag_configure("number",  foreground="#79c0ff")
        self.editor.tag_configure("builtin", foreground="#d2a8ff")
        self.editor.tag_configure("current_line", background="#161b22")

        # Insert starter text
        self.editor.insert("1.0", STARTER_CODE)
        self._highlight_all()
        self._update_line_numbers()

        # ── Autocomplete popup ────────────────────────────────────────────────
        self.popup = tk.Toplevel(self.root)
        self.popup.withdraw()
        self.popup.overrideredirect(True)
        self.popup.configure(bg="#1c2128")

        popup_border = tk.Frame(self.popup, bg="#30363d", padx=1, pady=1)
        popup_border.pack(fill=tk.BOTH, expand=True)

        self.popup_list = tk.Listbox(
            popup_border,
            font=("Courier New", 12),
            bg="#1c2128", fg="#e6edf3",
            selectbackground="#264f78",
            selectforeground="#58a6ff",
            relief=tk.FLAT, border=0,
            activestyle="none",
            width=26, height=6,
            highlightthickness=0,
        )
        self.popup_list.pack(padx=1, pady=1)

        # Bottom bar
        self.bottom_bar = tk.Frame(self.root, bg="#21262d", height=24)
        self.bottom_bar.pack(fill=tk.X, side=tk.BOTTOM)
        self.bottom_bar.pack_propagate(False)

        self.cursor_pos_label = tk.Label(
            self.bottom_bar, text="Ln 1, Col 1",
            font=("Courier New", 9), bg="#21262d", fg="#8b949e", padx=12
        )
        self.cursor_pos_label.pack(side=tk.RIGHT)

        self.suggestion_count_label = tk.Label(
            self.bottom_bar, text="",
            font=("Courier New", 9), bg="#21262d", fg="#8b949e", padx=12
        )
        self.suggestion_count_label.pack(side=tk.LEFT)

        # counters
        self._accepted = 0
        self._keystrokes_saved = 0

    def _stat_row(self, parent, label, value):
        frame = tk.Frame(parent, bg="#161b22")
        frame.pack(fill=tk.X, padx=14, pady=2)
        tk.Label(frame, text=label, font=("Courier New", 9), bg="#161b22",
                 fg="#8b949e", anchor="w").pack(side=tk.LEFT)
        val_lbl = tk.Label(frame, text=value, font=("Courier New", 9, "bold"),
                           bg="#161b22", fg="#58a6ff", anchor="e")
        val_lbl.pack(side=tk.RIGHT)
        return val_lbl

    def _snippet_btn(self, parent, name, code):
        btn = tk.Button(
            parent, text=f"  {name}",
            font=("Courier New", 9), bg="#161b22", fg="#8b949e",
            activebackground="#21262d", activeforeground="#e6edf3",
            relief=tk.FLAT, border=0, anchor="w", padx=14, pady=3,
            cursor="hand2",
            command=lambda c=code: self._insert_snippet(c)
        )
        btn.pack(fill=tk.X)
        btn.bind("<Enter>", lambda e, b=btn: b.config(fg="#e6edf3"))
        btn.bind("<Leave>", lambda e, b=btn: b.config(fg="#8b949e"))

    # --------------------------------------------------------------- Binds --
    def _bind_keys(self):
        self.editor.bind("<KeyRelease>", self._on_key_release)
        self.editor.bind("<Tab>",        self._on_tab)
        self.editor.bind("<Return>",     self._on_enter)
        self.editor.bind("<Escape>",     self._hide_popup)
        self.editor.bind("<Up>",         self._on_up)
        self.editor.bind("<Down>",       self._on_down)
        self.editor.bind("<BackSpace>",  self._on_backspace)
        self.popup_list.bind("<Double-Button-1>", self._on_popup_click)
        self.popup_list.bind("<ButtonRelease-1>",  self._on_popup_select)
        self.editor.bind("<ButtonRelease-1>",      self._on_mouse_click)
        self.editor.bind("<Configure>",  lambda e: self._update_line_numbers())

    # --------------------------------------------------------- Key handlers --
    def _on_key_release(self, event):
        ignore = {"Tab", "Return", "Escape", "Up", "Down",
                  "Left", "Right", "Control_L", "Control_R",
                  "Shift_L", "Shift_R", "Alt_L", "Alt_R"}
        if event.keysym in ignore:
            return

        self._update_line_numbers()
        self._highlight_all()
        self._update_cursor_pos()
        self._update_stats()

        word = self._current_word()
        if len(word) >= 1:
            self.suggestions = self.trie.search(word)
            # prioritize frequently-used words
            self.suggestions.sort(key=lambda w: -self.word_freq.get(w, 0))
            if self.suggestions and word not in self.suggestions:
                self._show_popup()
            else:
                self._hide_popup()
        else:
            self._hide_popup()

    def _on_tab(self, event):
        if self.popup_visible and self.suggestions:
            self._accept_suggestion()
            return "break"
        # insert 4 spaces for indentation
        self.editor.insert(tk.INSERT, "    ")
        return "break"

    def _on_enter(self, event):
        self._hide_popup()
        # Smart indent: match leading whitespace of current line
        pos = self.editor.index(tk.INSERT)
        line = pos.split(".")[0]
        line_text = self.editor.get(f"{line}.0", f"{line}.end")
        indent = len(line_text) - len(line_text.lstrip())
        extra = "    " if line_text.rstrip().endswith(":") else ""
        self.editor.insert(tk.INSERT, "\n" + " " * indent + extra)
        self._update_line_numbers()
        return "break"

    def _on_backspace(self, event):
        self.root.after(10, self._on_key_release_stub)

    def _on_key_release_stub(self):
        self._update_line_numbers()
        self._highlight_all()
        self._update_cursor_pos()
        word = self._current_word()
        if len(word) >= 1:
            self.suggestions = self.trie.search(word)
            self.suggestions.sort(key=lambda w: -self.word_freq.get(w, 0))
            if self.suggestions and word not in self.suggestions:
                self._show_popup()
                return
        self._hide_popup()

    def _on_up(self, event):
        if self.popup_visible:
            if self.suggestion_index > 0:
                self.suggestion_index -= 1
            self.popup_list.selection_clear(0, tk.END)
            self.popup_list.selection_set(self.suggestion_index)
            self.popup_list.activate(self.suggestion_index)
            return "break"

    def _on_down(self, event):
        if self.popup_visible:
            if self.suggestion_index < len(self.suggestions) - 1:
                self.suggestion_index += 1
            self.popup_list.selection_clear(0, tk.END)
            self.popup_list.selection_set(self.suggestion_index)
            self.popup_list.activate(self.suggestion_index)
            return "break"

    def _on_popup_click(self, event):
        self._accept_suggestion()

    def _on_popup_select(self, event):
        idx = self.popup_list.curselection()
        if idx:
            self.suggestion_index = idx[0]

    def _on_mouse_click(self, event):
        self._hide_popup()
        self._update_cursor_pos()

    # ----------------------------------------------------------- Popup logic --
    def _show_popup(self):
        self.popup_list.delete(0, tk.END)
        self.suggestion_index = 0

        for i, word in enumerate(self.suggestions[:8]):
            prefix = self._current_word()
            display = f"  {word}"
            if self.word_freq.get(word, 0) > 0:
                display += f"  ✦"
            self.popup_list.insert(tk.END, display)

        self.popup_list.config(height=min(len(self.suggestions), 8))
        self.popup_list.selection_set(0)
        self.popup_list.activate(0)

        # Position below cursor
        try:
            bbox = self.editor.bbox(tk.INSERT)
            if not bbox:
                return
            x = self.editor.winfo_rootx() + bbox[0]
            y = self.editor.winfo_rooty() + bbox[1] + bbox[3] + 2
            self.popup.geometry(f"+{x}+{y}")
            self.popup.deiconify()
            self.popup.lift()
            self.popup_visible = True

            count = len(self.suggestions)
            self.suggestion_count_label.config(
                text=f"  {count} suggestion{'s' if count != 1 else ''}  •  Tab to accept"
            )
        except Exception:
            self._hide_popup()

    def _hide_popup(self, event=None):
        self.popup.withdraw()
        self.popup_visible = False
        self.suggestions = []
        self.suggestion_count_label.config(text="")
        if event:
            return "break"

    def _accept_suggestion(self):
        if not self.suggestions:
            return
        chosen = self.suggestions[self.suggestion_index].strip().rstrip("✦").strip()
        word = self._current_word()

        # Delete the current partial word
        cursor = self.editor.index(tk.INSERT)
        line, col = map(int, cursor.split("."))
        start = f"{line}.{col - len(word)}"
        self.editor.delete(start, cursor)
        self.editor.insert(start, chosen)

        # Track
        self._accepted += 1
        self._keystrokes_saved += len(chosen) - len(word)
        self.word_freq[chosen] = self.word_freq.get(chosen, 0) + 1
        if chosen not in self.typed_words:
            self.typed_words.append(chosen)

        self._hide_popup()
        self._highlight_all()
        self._update_stats()

    # --------------------------------------------------------- Snippet insert --
    def _insert_snippet(self, code):
        self.editor.insert(tk.INSERT, code)
        self._highlight_all()
        self._update_line_numbers()
        self.editor.focus_set()

    # ------------------------------------------------------- Helper methods --
    def _current_word(self):
        cursor = self.editor.index(tk.INSERT)
        line, col = map(int, cursor.split("."))
        line_text = self.editor.get(f"{line}.0", f"{line}.{col}")
        # grab the last continuous word
        word = ""
        for ch in reversed(line_text):
            if ch.isalnum() or ch == "_":
                word = ch + word
            else:
                break
        return word

    def _on_yscroll(self, *args):
        self._vscroll.set(*args)
        self.line_numbers.yview_moveto(args[0])

    def _on_vscroll(self, *args):
        self.editor.yview(*args)
        self.line_numbers.yview(*args)

    def _update_line_numbers(self):
        self.line_numbers.config(state=tk.NORMAL)
        self.line_numbers.delete("1.0", tk.END)
        total = int(self.editor.index("end-1c").split(".")[0])
        lines = "\n".join(str(i) for i in range(1, total + 1))
        self.line_numbers.insert("1.0", lines)
        self.line_numbers.config(state=tk.DISABLED)
        # sync scroll
        first = self.editor.yview()[0]
        self.line_numbers.yview_moveto(first)

    def _update_cursor_pos(self):
        pos = self.editor.index(tk.INSERT)
        line, col = pos.split(".")
        self.cursor_pos_label.config(text=f"Ln {line}, Col {int(col)+1}")

    def _update_stats(self):
        content = self.editor.get("1.0", tk.END)
        words = [w for w in content.split() if w.strip()]
        unique = len(set(w.strip("(),:.'\"") for w in words if w.isidentifier()))
        self.stat_words.config(text=str(len(words)))
        self.stat_accepted.config(text=str(self._accepted))
        self.stat_keystrokes.config(text=str(max(0, self._keystrokes_saved)))
        self.stat_unique.config(text=str(unique))

    # -------------------------------------------------- Syntax highlighting --
    def _highlight_all(self):
        import re
        content = self.editor.get("1.0", tk.END)

        for tag in ("keyword", "string", "comment", "number", "builtin"):
            self.editor.tag_remove(tag, "1.0", tk.END)

        patterns = [
            ("comment", r"#[^\n]*"),
            ("string",  r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"[^"\n]*"|\'[^\'\n]*\''),
            ("number",  r"\b\d+\.?\d*\b"),
            ("keyword", r"\b(def|class|return|import|from|if|elif|else|for|while|"
                        r"in|not|and|or|is|True|False|None|try|except|finally|"
                        r"with|as|pass|break|continue|lambda|yield|global|nonlocal|"
                        r"del|raise|assert|async|await)\b"),
            ("builtin", r"\b(print|len|range|input|int|str|float|list|dict|set|"
                        r"tuple|type|isinstance|hasattr|getattr|setattr|enumerate|"
                        r"zip|map|filter|sorted|reversed|open|super|self)\b"),
        ]

        for tag, pattern in patterns:
            for m in re.finditer(pattern, content):
                start_idx = f"1.0+{m.start()}c"
                end_idx   = f"1.0+{m.end()}c"
                self.editor.tag_add(tag, start_idx, end_idx)


# ---------------------------------------------------------------- Constants --
STARTER_CODE = '''\
# Welcome to SmartType!
# Start typing to see autocomplete in action.
# Use Tab to accept a suggestion, Esc to dismiss.

def greet(name):
    message = "Hello, " + name
    print(message)
    return message

# Try typing: def, class, print, import, for, while...
'''


def main():
    root = tk.Tk()
    app = AutocompleteEditor(root)
    root.mainloop()


if __name__ == "__main__":
    main()