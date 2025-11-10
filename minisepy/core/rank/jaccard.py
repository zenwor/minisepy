from minisepy.core.rank.base import MiniRanker
from minisepy.data import DocumentCollection
from typing import List, Tuple, Set, Dict

class JaccardRanker(MiniRanker):
    def __init__(self):
        super().__init__(name="jaccard")
    
    def rank(self, query: str, doc_ids: List[int], collection: DocumentCollection,
            matched_terms_per_doc: dict = None, **kwargs) -> List[Tuple[int, float, str]]:
        
        results = []
        for doc_id in doc_ids:
            doc = collection[doc_id]
            doc_terms = self._tokenize(doc.content)  # Preprocessed content tokens
            query_terms = set(query.lower().split())
            
            # Use actual matched terms if available, else all query terms
            if matched_terms_per_doc and doc_id in matched_terms_per_doc:
                # CRITICAL: Filter to only terms that exist in THIS document
                all_matched = matched_terms_per_doc[doc_id]
                matched_terms = all_matched & doc_terms  # Intersection!
            else:
                matched_terms = query_terms & doc_terms
            
            # Classic Jaccard: intersection / union
            union = doc_terms | matched_terms
            intersection = doc_terms & matched_terms
            score = len(intersection) / len(union) if union else 0.0
            
            # Generate snippet using original content and FILTERED matched terms
            snippet = self._generate_snippet(doc.original_content, matched_terms)
            results.append((doc_id, score, snippet))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return results
    
    @staticmethod
    def _tokenize(text: str) -> Set[str]:
        return set(text.lower().split())
    
    @staticmethod
    def _generate_snippet(content: str, matched_terms: Set[str], max_chars: int = 150) -> str:
        """
        Generate snippet from original content showing matched terms.
        matched_terms should already be filtered to only terms in this document.
        """
        if not matched_terms or not content:
            return content[:max_chars] + ("..." if len(content) > max_chars else "")
        
        content_lower = content.lower()
        
        # Find all occurrences of matched terms
        term_positions = []
        for term in matched_terms:
            if not term:
                continue
            pos = 0
            while True:
                pos = content_lower.find(term.lower(), pos)
                if pos == -1:
                    break
                term_positions.append(pos)
                pos += len(term)
        
        if not term_positions:
            return content[:max_chars] + ("..." if len(content) > max_chars else "")
        
        # Use the first matched position
        first_pos = min(term_positions)
        
        # Center snippet around first match
        start = max(0, first_pos - max_chars // 3)
        end = min(len(content), start + max_chars)
        
        snippet = content[start:end]
        
        # Clean up word boundaries
        if start > 0:
            space_idx = snippet.find(' ')
            if 0 < space_idx < 20:
                snippet = snippet[space_idx + 1:]
            snippet = "..." + snippet
        
        if end < len(content):
            space_idx = snippet.rfind(' ')
            if space_idx > len(snippet) - 20:
                snippet = snippet[:space_idx]
            snippet = snippet + "..."
        
        return snippet