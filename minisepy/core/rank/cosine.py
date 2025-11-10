import math
from collections import Counter
from typing import List, Tuple, Dict, Set
from minisepy.core.rank.base import MiniRanker
from minisepy.data import DocumentCollection

class CosineRanker(MiniRanker):
    def __init__(self):
        super().__init__(name="cosine")
        self.idf_cache = {}
        self.total_docs = 0

    def rank(
        self,
        query: str,
        doc_ids: List[int],
        collection: DocumentCollection,
        matched_terms_per_doc: Dict[int, Set[str]] = None,
        **kwargs
    ) -> List[Tuple[int, float, str]]:

        if not doc_ids:
            return []

        self.total_docs = len(collection)
        query_terms = query.lower().split()
        self._calculate_idf(query_terms, collection)

        # Build normalized query vector
        query_vector = self._build_vector(query_terms)

        results = []
        for doc_id in doc_ids:
            doc = collection[doc_id]
            doc_terms = doc.content.lower().split()

            # Build normalized document vector
            doc_vector = self._build_vector(doc_terms)

            # Compute cosine similarity
            score = self._cosine_similarity(query_vector, doc_vector)

            # Determine matched terms for snippet
            if matched_terms_per_doc and doc_id in matched_terms_per_doc:
                matched_terms = matched_terms_per_doc[doc_id] & set(doc_terms)
            else:
                matched_terms = set(query_terms) & set(doc_terms)

            snippet = self._generate_snippet(doc.original_content, matched_terms)
            results.append((doc_id, score, snippet))

        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def _calculate_idf(self, terms: List[str], collection: DocumentCollection) -> None:
        for term in set(terms):
            if term not in self.idf_cache:
                doc_freq = sum(1 for doc in collection.documents if term in doc.content.lower())
                self.idf_cache[term] = math.log10(self.total_docs / doc_freq) if doc_freq else 0.0

    def _build_vector(self, terms: List[str]) -> Dict[str, float]:
        tf_counter = Counter(terms)
        vector = {}
        for term, tf in tf_counter.items():
            log_tf = 1 + math.log10(tf) if tf > 0 else 0
            vector[term] = log_tf * self.idf_cache.get(term, 0.0)
        # Normalize vector
        norm = math.sqrt(sum(weight**2 for weight in vector.values()))
        if norm > 0:
            vector = {term: weight / norm for term, weight in vector.items()}
        return vector

    @staticmethod
    def _cosine_similarity(vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        common_terms = set(vec1.keys()) & set(vec2.keys())
        if not common_terms:
            return 0.0
        return sum(vec1[t] * vec2[t] for t in common_terms)

    @staticmethod
    def _generate_snippet(content: str, matched_terms: Set[str], max_chars: int = 150) -> str:
        """
        Generate snippet around first matched term in original content.
        """
        if not matched_terms or not content:
            snippet = content[:max_chars]
            return snippet + "..." if len(content) > max_chars else snippet

        content_lower = content.lower()
        first_pos = None
        for term in matched_terms:
            pos = content_lower.find(term.lower())
            if pos != -1 and (first_pos is None or pos < first_pos):
                first_pos = pos

        if first_pos is None:
            snippet = content[:max_chars]
            return snippet + "..." if len(content) > max_chars else snippet

        start = max(0, first_pos - max_chars // 3)
        end = min(len(content), start + max_chars)
        snippet = content[start:end]

        if start > 0:
            snippet = "..." + snippet
        if end < len(content):
            snippet += "..."
        return snippet
