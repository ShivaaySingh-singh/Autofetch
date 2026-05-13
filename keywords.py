"""
Python Keywords, Builtins, and Code Snippets
This is the dictionary loaded into the Trie at startup.
"""

PYTHON_KEYWORDS = [
    # Control flow
    "if", "elif", "else", "for", "while", "break", "continue", "pass",
    "return", "yield", "raise", "try", "except", "finally", "with", "as",
    # Definitions
    "def", "class", "lambda", "async", "await",
    # Imports
    "import", "from",
    # Logical
    "and", "or", "not", "in", "is",
    # Values
    "True", "False", "None",
    # Scope
    "global", "nonlocal", "del", "assert",
    # Built-in functions
    "print", "input", "len", "range", "type", "int", "str", "float",
    "bool", "list", "dict", "set", "tuple", "bytes",
    "open", "close", "read", "write", "append",
    "sorted", "reversed", "enumerate", "zip", "map", "filter",
    "sum", "min", "max", "abs", "round", "pow",
    "isinstance", "issubclass", "hasattr", "getattr", "setattr", "delattr",
    "super", "self", "cls",
    "format", "repr", "str",
    "any", "all", "next", "iter",
    # Common methods
    "split", "join", "strip", "replace", "find", "startswith", "endswith",
    "upper", "lower", "title", "count", "index", "insert", "remove", "pop",
    "keys", "values", "items", "get", "update",
    # Common modules
    "math", "random", "os", "sys", "time", "datetime", "json",
    "string", "re", "collections", "itertools", "functools",
    # Common variable names
    "name", "value", "result", "message", "count", "total", "index",
    "data", "item", "items", "numbers", "words", "lines", "text",
    "filename", "file", "path", "error", "response", "output", "input",
    "first", "last", "current", "previous", "next", "temp", "flag",
    # Common patterns
    "main", "run", "start", "stop", "init", "setup", "reset", "update",
    "create", "delete", "remove", "add", "calculate", "display", "show",
    "check", "validate", "load", "save", "process", "handle", "generate",
]

SNIPPETS = {
    "def func()":   "def function_name(params):\n    # body\n    pass\n",
    "for loop":     "for item in items:\n    print(item)\n",
    "while loop":   "while condition:\n    # body\n    pass\n",
    "if / else":    "if condition:\n    pass\nelse:\n    pass\n",
    "try / except": "try:\n    pass\nexcept Exception as e:\n    print(e)\n",
    "class":        "class MyClass:\n    def __init__(self):\n        pass\n\n    def method(self):\n        pass\n",
    "list comp":    "result = [item for item in items if condition]\n",
    "read file":    'with open("filename.txt", "r") as file:\n    content = file.read()\n',
}