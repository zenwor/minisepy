"""
This script contains an example usage of minisepy framework, on client side.

Example usage:
    uv run python3 app.py --corpus ...
"""


from minisepy.utils import std_parse_args
from minisepy.data import download_corpus
from minisepy.core import MiniSearchEngine

if __name__ == "__main__":
    args = std_parse_args()  # Parse standard arguments from cmdline
    corpus = download_corpus(args.corpus, limit=50, output_dir="./corpus_data/", force=True)
    engine = MiniSearchEngine(index=args.index, rank=args.rank, collection=corpus)
    