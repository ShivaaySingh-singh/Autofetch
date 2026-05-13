"""
Trie Data Structure for Prefix-Based Autocomplete
Each node stores a character and whether it ends a word.
"""


class TrieNode:
    def __init__(self):
        self.children = {}   # char -> TrieNode
        self.is_end = False  # marks end of a complete word


class Trie:
    def __init__(self):
        self.root = TrieNode()
        self._word_count = 0

    def insert(self, word: str):
        """Insert a word into the trie."""
        if not word:
            return
        node = self.root
        for char in word.lower():
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        if not node.is_end:
            node.is_end = True
            self._word_count += 1

    def search(self, prefix: str, max_results: int = 10) -> list:
        """
        Return all words in the trie that start with the given prefix.
        Returns up to max_results matches, sorted alphabetically.
        """
        if not prefix:
            return []

        prefix = prefix.lower()
        node = self.root

        # Navigate to the end of the prefix
        for char in prefix:
            if char not in node.children:
                return []    # prefix not found at all
            node = node.children[char]

        # Collect all words from this node onwards
        results = []
        self._collect(node, prefix, results, max_results)
        return sorted(results)[:max_results]

    def _collect(self, node: TrieNode, current: str, results: list, limit: int):
        """Recursively collect all complete words from this node."""
        if len(results) >= limit:
            return
        if node.is_end:
            results.append(current)
        for char, child in sorted(node.children.items()):
            if len(results) >= limit:
                break
            self._collect(child, current + char, results, limit)

    def contains(self, word: str) -> bool:
        """Check if an exact word exists in the trie."""
        node = self.root
        for char in word.lower():
            if char not in node.children:
                return False
            node = node.children[char]
        return node.is_end

    

    def delete(self, word: str) -> bool:
        """Remove a word from the trie. Returns True if deleted."""
        return self._delete_helper(self.root, word.lower(), 0)

    def _delete_helper(self, node: TrieNode, word: str, depth: int) -> bool:
        if depth == len(word):
            if not node.is_end:
                return False
            node.is_end = False
            self._word_count -= 1
            return len(node.children) == 0
        char = word[depth]
        if char not in node.children:
            return False
        should_delete_child = self._delete_helper(node.children[char], word, depth + 1)
        if should_delete_child:
            del node.children[char]
            return not node.is_end and len(node.children) == 0
        return False

     
    @property
    def word_count(self):
        return self._word_count