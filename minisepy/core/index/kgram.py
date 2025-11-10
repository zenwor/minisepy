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
                # track vocab
                if term not in self.vocab:
                    self.vocab.add(term)
                    padded = f"${term}$"
                    for i in range(len(padded) - self.k + 1):
                        kg = padded[i:i+self.k]
                        self.kgrams[kg].add(term)
                
                # track doc occurrences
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
            # Determine if wildcard exists before/after this segment
            has_wildcard_before = (position > 0)
            has_wildcard_after = (position < num_pieces - 1)
            
            # Add appropriate padding
            if not has_wildcard_before and not has_wildcard_after:
                # No wildcards: exact match
                padded = f"${segment}$"
            elif not has_wildcard_before:
                # Start of pattern, wildcard after: segment*
                padded = f"${segment}"
            elif not has_wildcard_after:
                # End of pattern, wildcard before: *segment
                padded = f"{segment}$"
            else:
                # Wildcards on both sides: *segment*
                padded = segment
            
            # Extract k-grams
            seg_kgrams = set()
            if len(padded) >= self.k:
                # Normal case: segment is long enough
                for i in range(len(padded) - self.k + 1):
                    kg = padded[i:i+self.k]
                    seg_kgrams.add(kg)
            else:
                # Segment too short: can't generate k-grams
                # We'll use the padded string itself as a "pseudo k-gram"
                # and match it as a substring in our k-grams
                seg_kgrams.add(padded)
            
            # Find matching terms
            hits = set()
            for kg in seg_kgrams:
                if kg in self.kgrams:
                    # Direct k-gram match
                    hits |= self.kgrams[kg]
                elif len(kg) < self.k:
                    # Short segment: find all k-grams that contain it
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

    def search(self, term: str):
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