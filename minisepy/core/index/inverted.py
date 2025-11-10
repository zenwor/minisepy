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

        # return a dict: doc_id -> matched terms
        doc_matches = {doc_id: set() for doc_id in result}
        for tok in tokens:
            if tok in {"AND", "OR", "NOT"}:
                continue
            term_docs = get_docs(tok)
            for doc_id in term_docs & result:
                doc_matches[doc_id].add(tok.lower())
        return doc_matches

    def preprocess_query(self, query: str) -> str:
        tokens = word_tokenize(query)
        cleaned_tokens = [t.lower() for t in tokens if t.isalpha() and t.lower() not in STOPWORDS_EN]
        return " ".join(cleaned_tokens)