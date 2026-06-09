class TrieNode:
    def __init__(self):
        self.children = {}
        self.value = None
        self.is_end = False


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def put(self, key: str, value):
        node = self.root
        for char in key:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True
        node.value = value

    def get(self, key: str):
        node = self.root
        for char in key:
            if char not in node.children:
                return None
            node = node.children[char]
        return node.value if node.is_end else None

    def _collect_all_words(self, node: TrieNode, prefix: str, words: list):
        if node.is_end:
            words.append(prefix)
        for char, child in node.children.items():
            self._collect_all_words(child, prefix + char, words)
