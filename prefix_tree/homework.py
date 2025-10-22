from trie import Trie


class Homework(Trie):
    def count_words_with_suffix(self, pattern: str) -> int:
        """Count how many words in Trie end with the given suffix."""
        if not isinstance(pattern, str) or not pattern:
            raise TypeError(
                f"Invalid suffix. Pattern = {pattern} must be a non-empty string"
            )

        words = []

        def dfs(node, current_word):
            if node.value is not None:
                words.append(current_word)
            for char, child in node.children.items():
                dfs(child, current_word + char)

        dfs(self.root, "")
        pattern = pattern.lower()
        return sum(1 for word in words if word.lower().endswith(pattern.lower()))

    def has_prefix(self, prefix: str) -> bool:
        """Check if any word in Trie starts with given prefix."""
        if not isinstance(prefix, str) or not prefix:
            raise TypeError(
                f"Invalid prefix. Prefix = {prefix} must be a non-empty string")

        current = self.root
        for char in prefix.lower():
            if char not in current.children:
                return False
            current = current.children[char]
        return True
