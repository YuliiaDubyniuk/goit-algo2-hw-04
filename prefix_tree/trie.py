class TrieNode:
    def __init__(self):
        self.children = {}
        self.value = None


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def put(self, word: str, value=None):
        """Insert a word into the Trie."""
        current = self.root
        for c in word.lower():
            if c not in current.children:
                current.children[c] = TrieNode()
            current = current.children[c]
        current.value = value

    def get(self, word: str):
        """Return value for a word if it exists."""
        current = self.root
        for c in word.lower():
            if c not in current.children:
                return None
            current = current.children[c]
        return current.value
