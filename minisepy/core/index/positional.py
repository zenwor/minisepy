# minisepy/core/index/positional.py
from minisepy.core.index.base import MiniIndexer
import re
from collections import defaultdict


class PositionalIndex(MiniIndexer):
    def __init__(self):
        super().__init__("positional")
        self.index = defaultdict(lambda: defaultdict(list))

    def build(self, collection):
        for doc in collection.documents:
            tokens = re.findall(r"\w+", doc.content.lower())
            for pos, term in enumerate(tokens):
                self.index[term][doc.id].append(pos)

    def search(self, phrase: str):
        terms = re.findall(r"\w+", phrase.lower())
        if not terms:
            return set()

        # Start from docs containing the first term
        result_docs = set(self.index[terms[0]].keys())

        for term in terms[1:]:
            result_docs &= set(self.index[term].keys())

        # Filter by checking positional adjacency
        final_docs = set()
        for doc_id in result_docs:
            positions = [self.index[term][doc_id] for term in terms]
            for p in positions[0]:
                if all((p + i) in positions[i] for i in range(len(terms))):
                    final_docs.add(doc_id)
                    break

        return final_docs
