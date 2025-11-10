# minisepy/core/rank/base.py
from abc import ABC, abstractmethod
from typing import List, Tuple, Any
from minisepy.data import DocumentCollection

class MiniRanker(ABC):
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    def rank(self, query: str, doc_ids: List[int], collection: DocumentCollection, **kwargs) -> List[Tuple[int, float]]:
        pass
    
    def __repr__(self):
        return f"<MiniRanker name={self.name}>"