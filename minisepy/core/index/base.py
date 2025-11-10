# minisepy/core/index/base.py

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

    def save(self, path: str) -> None:
        raise NotImplementedError(f"{self.__class__.__name__} does not implement save()")

    def load(self, path: str) -> None:
        raise NotImplementedError(f"{self.__class__.__name__} does not implement load()")

    def __repr__(self):
        return f"<MiniIndexer name={self.name}, built={self.index is not None}>"
