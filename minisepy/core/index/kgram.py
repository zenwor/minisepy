from minisepy.core.index.base import MiniIndexer
import re
from collections import defaultdict

class KGramIndex(MiniIndexer):
    def __init__(self, k=3):
        super().__init__("kgram")
        self.k = k
        self.kgrams = defaultdict(set)       # kgram -> set(terms)
        self.term_docs = defaultdict(set)    # term -> set(doc_ids)
        self.vocab = set()

    def build(self, collection):
        for doc in collection.documents:
            tokens = re.findall(r"\w+", doc.content.lower())
            for term in tokens:
                if term not in self.vocab:
                    self.vocab.add(term)
                    padded = f"${term}$"
                    for i in range(len(padded) - self.k + 1):
                        kg = padded[i:i+self.k]
                        self.kgrams[kg].add(term)
                
                self.term_docs[term].add(doc.id)

    def preprocess_query(self, query: str):
        return [t for t in query.lower().split() if t]

    def wildcard_candidates(self, pattern: str):
        pattern = pattern.lower()
        pieces = pattern.split("*")
        
        # Remove empty strings but track original positions
        segments = [(i, p) for i, p in enumerate(pieces) if p]
        
        if not segments:
            return set()

        candidates = None
        num_pieces = len(pieces)
        
        for position, segment in segments:
            has_wildcard_before = (position > 0)
            has_wildcard_after = (position < num_pieces - 1)
            
            if not has_wildcard_before and not has_wildcard_after:
                padded = f"${segment}$"
            elif not has_wildcard_before:
                padded = f"${segment}"
            elif not has_wildcard_after:
                padded = f"{segment}$"
            else:
                padded = segment
            
            # Extract k-grams
            seg_kgrams = set()
            if len(padded) >= self.k:
                for i in range(len(padded) - self.k + 1):
                    kg = padded[i:i+self.k]
                    seg_kgrams.add(kg)
            else:
                seg_kgrams.add(padded)
            
            hits = set()
            for kg in seg_kgrams:
                if kg in self.kgrams:
                    hits |= self.kgrams[kg]
                elif len(kg) < self.k:
                    for indexed_kg, terms in self.kgrams.items():
                        if kg in indexed_kg:
                            hits |= terms
            
            # Intersect with previous candidates
            candidates = hits if candidates is None else candidates & hits
            if not candidates:
                return set()

        # Final regex filter
        regex = "^" + re.escape(pattern).replace("\\*", ".*") + "$"
        rx = re.compile(regex)
        return {t for t in candidates if rx.match(t)}

    def search(self, query: str):
        query_terms = self.preprocess_query(query)

        if not query_terms:
            return []

        # Search for each term separately
        term_results = {}
        for term in query_terms:
            res = self.search_term(term)
            term_results[term] = res
        
        doc_sets = [set(term_results[term].keys()) for term in query_terms]
        common_docs = set.intersection(*doc_sets) if doc_sets else set()
        
        indexer_result = {}
        for doc_id in common_docs:
            matched_terms = set()
            for term in query_terms:
                matched_terms.update(term_results[term][doc_id])
            indexer_result[doc_id] = matched_terms
        
        # Determine doc_ids and matched_terms per doc
        doc_ids = list(indexer_result.keys()) if indexer_result else []
        matched_terms_per_doc = indexer_result if indexer_result else None

        return doc_ids, matched_terms_per_doc
        
    def search_term(self, term: str):
        term = term.lower()
        is_wildcard = "*" in term

        if not is_wildcard:
            # Exact match
            matched_docs = {}
            for doc_id in self.term_docs.get(term, []):
                matched_docs[doc_id] = {term}
            return matched_docs

        # Wildcard match
        matched_terms = self.wildcard_candidates(term)
        if not matched_terms:
            return {}

        doc_matches = {}
        for t in matched_terms:
            for doc_id in self.term_docs.get(t, []):
                doc_matches.setdefault(doc_id, set()).add(t)
        return doc_matches

    
    def search_wildcard(self, pattern: str):
        matched_terms = self.wildcard_candidates(pattern)
        if not matched_terms:
            return set(), []
        
        # Collect all document IDs that contain any of the matched terms
        doc_ids = set()
        for term in matched_terms:
            doc_ids.update(self.term_docs.get(term, set()))
        
        return doc_ids, sorted(matched_terms)
    
    def format_search_results(self, search_results: dict) -> tuple:
        if not search_results:
            return set(), []
        
        doc_ids = set(search_results.keys())
        all_matched_terms = set()
        for terms in search_results.values():
            all_matched_terms.update(terms)
        
        return doc_ids, sorted(all_matched_terms)