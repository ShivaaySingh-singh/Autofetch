from trie import Trie

t = Trie()

# Step 1 - kuch words daalo
t.insert("def")
t.insert("del")
t.insert("delete")
t.insert("print")
t.insert("process")
t.insert("de")

print("=== Test 1: Basic search ===")
print(t.search("de"))       # chahiye: ['de', 'def', 'del', 'delete']
print(t.search("pr"))       # chahiye: ['print', 'process']
print(t.search("xyz"))      # chahiye: []  (koi word nahi)

print("\n=== Test 2: Single letter ===")
print(t.search("d"))        # chahiye: ['de', 'def', 'del', 'delete']
print(t.search("p"))        # chahiye: ['print', 'process']

print("\n=== Test 3: Pura word ===")
print(t.search("def"))      # chahiye: ['def']  (sirf exact match)
print(t.search("print"))    # chahiye: ['print']

print("\n=== Test 4: Word count ===")
print(t.word_count)         # chahiye: 6

print("\n=== Test 5: Contains check ===")
print(t.contains("def"))    # chahiye: True
print(t.contains("de"))     # chahiye: True
print(t.contains("d"))      # chahiye: False  (sirf "d" insert nahi kiya)