# minisepy/core/index/inverted.py
from minisepy.core.index.base import MiniIndexer
import re

class InvertedIndex(MiniIndexer):
    def __init__(self):
        super().__init__("inverted")
        self.index = {}

    def build(self, collection):
        for doc in collection.documents:
            tokens = re.findall(r"\w+", doc.content.lower())
            for term in set(tokens):
                self.index.setdefault(term, set()).add(doc.id)

    def search(self, query: str):
        query = query.upper()
        tokens = re.findall(r'\w+|AND|OR|NOT', query)

        def get_docs(term):
            return self.index.get(term.lower(), set())

        result = set()
        op = None

        for tok in tokens:
            if tok in {"AND", "OR", "NOT"}:
                op = tok
            else:
                docs = get_docs(tok)
                if op == "NOT":
                    docs = set(range(len(self.index))) - docs
                if not result:
                    result = docs
                elif op == "AND":
                    result &= docs
                elif op == "OR":
                    result |= docs
                op = None

        return result

    def __repr__(self):
        lines = [f"{term} -> {sorted(list(docs))}" for term, docs in self.index.items()]
        return "\n".join(lines)
