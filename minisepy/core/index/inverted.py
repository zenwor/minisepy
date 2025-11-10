# minisepy/core/index/inverted.py
from minisepy.core.index.base import MiniIndexer
import re
from nltk.tokenize import word_tokenize

class InvertedIndex(MiniIndexer):
    def __init__(self):
        super().__init__("inverted")
        self.index = {}  # term -> set(doc_ids)
        self.all_docs = set()

    def build(self, collection):
        self.all_docs = set(doc.id for doc in collection.documents)
        for doc in collection.documents:
            tokens = re.findall(r'\w+', doc.content.lower())
            for term in set(tokens):
                self.index.setdefault(term, set()).add(doc.id)

    def search(self, query: str):
        query = self.preprocess_query(query)
        tokens = re.findall(r'\w+|AND|OR|NOT', query)

        def get_docs(term):
            return self.index.get(term.lower(), set())

        result = set()
        op = None

        for tok in tokens:
            tok_upper = tok.upper()
            if tok_upper in {"AND", "OR", "NOT"}:
                op = tok_upper
            else:
                docs = get_docs(tok)
                if op == "NOT":
                    docs = self.all_docs - docs
                if not result:
                    result = docs
                elif op == "AND":
                    result &= docs
                elif op == "OR":
                    result |= docs
                op = None

        doc_matches = {doc_id: set() for doc_id in result}
        for tok in tokens:
            if tok.upper() in {"AND", "OR", "NOT"}:
                continue
            term_docs = get_docs(tok)
            for doc_id in term_docs & result:
                doc_matches[doc_id].add(tok.lower())

        return result, doc_matches

    def preprocess_query(self, query: str) -> str:
        tokens = word_tokenize(query)
        cleaned_tokens = [t.lower() if t.isalpha() else t.upper() for t in tokens]
        return " ".join(cleaned_tokens)

    def print_index(self):
        for term, docs in sorted(self.index.items()):
            print(f"{term}: {sorted(docs)}")
