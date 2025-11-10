from minisepy.core.index.base import MiniIndexer
import re
from collections import defaultdict

class PositionalIndex(MiniIndexer):
    def __init__(self):
        super().__init__("positional")
        self.index = defaultdict(lambda: defaultdict(lambda: {'positions': [], 'freq': 0}))
        
    def _tokenize(self, text: str):
        cleaned = re.sub(r"[“”‘’—–\-]", " ", text.lower())
        return re.findall(r"[a-z]+", cleaned)

    def build(self, collection):
        for doc in collection.documents:
            tokens = self._tokenize(doc.original_content)
            for pos, term in enumerate(tokens):
                self.index[term][doc.id]['positions'].append(pos)
                self.index[term][doc.id]['freq'] += 1

        # bonus
        for term in self.index:
            self.index[term] = dict(sorted(
                self.index[term].items(),
                key=lambda x: x[1]['freq']  
            ))

    def search(self, query: str):
        query = self.preprocess_query(query)

        terms = self._tokenize(query)
        if not terms:
            return set(), {}

        result_docs = set(self.index[terms[0]].keys())
        for term in terms[1:]:
            result_docs &= set(self.index[term].keys())

        final_docs = set()

        for doc_id in result_docs:
            positions_lists = [self.index[term][doc_id]["positions"] for term in terms]
            for p in positions_lists[0]:
                if all((p + i) in positions_lists[i] for i in range(len(terms))):
                    final_docs.add(doc_id)
                    break

        return final_docs, None

    def preprocess_query(self, query: str) -> str:
        tokens = self._tokenize(query)
        return " ".join(tokens)
