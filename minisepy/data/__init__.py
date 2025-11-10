CORPUS_LIST = ("reuters", "gutenberg", "newsgroups")

from minisepy.data.document import Document, DocumentCollection
from minisepy.data.download import download_corpus

__all__ = ["Document", "DocumentCollection", "download_corpus"]