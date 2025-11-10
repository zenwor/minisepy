# minisepy/core/index/kgram.py
from minisepy.core.index.base import MiniIndexer
import re


class KGramIndex(MiniIndexer):
    def __init__(self, k=3):
        super().__init__("kgram")
        self.k = k
        self.kgrams = {}
        self.vocab = set()

    def build(self, collection):
        for doc in collection.documents:
            tokens = re.findall(r"\w+", doc.content.lower())
            for term in tokens:
                if term not in self.vocab:
                    self.vocab.add(term)
                    padded = f"${term}$"
                    for i in range(len(padded) - self.k + 1):
                        kgram = padded[i:i + self.k]
                        self.kgrams.setdefault(kgram, set()).add(term)

    def search(self, pattern: str):
        regex = "^" + pattern.replace("*", ".*") + "$"
        parts = pattern.split("*")
        grams = set()

        for part in parts:
            if not part:
                continue
            padded = f"${part}$"
            for i in range(len(padded) - self.k + 1):
                grams.add(padded[i:i + self.k])

        candidates = None
        for gram in grams:
            terms = self.kgrams.get(gram, set())
            candidates = terms if candidates is None else candidates & terms

        if not candidates:
            return set()

        # Filter by regex match
        matches = [t for t in candidates if re.match(regex, t)]
        return set(matches)
