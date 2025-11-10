CORPUS_LIST = ("reuters", "gutenberg", "newsgroups")

from minisepy.data.document import Document, DocumentCollection
from minisepy.data.download import download_corpus
from minisepy.data.preprocess import (
    preprocess_text, 
    preprocess_collection,
)

__all__ = [
    "Document", 
    "DocumentCollection", 
    "download_corpus", 
    "preprocess_text", 
    "preprocess_collection", 
]