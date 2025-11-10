from abc import ABC, abstractmethod
from typing import Any
from minisepy.data import DocumentCollection


class MiniIndexer(ABC):
    """
    Base interface for all indexers in minisepy.
    Each subclass must define how it builds and queries its index.
    """

    def __init__(self, name: str):
        self.name = name
        self.index = None
        
    @abstractmethod
    def build(self, collection: DocumentCollection) -> None:
        pass

    @abstractmethod
    def search(self, query: str, **kwargs) -> Any:
        pass
    
    @abstractmethod
    def preprocess_query(self, query: str) -> str:
        pass
    
    def __repr__(self):
        return f"<MiniIndexer name={self.name}, built={self.index is not None}>"