import argparse

from minisepy.core.index import INDEX_METHODS
from minisepy.core.rank import RANK_METHODS
from minisepy.data import CORPUS_LIST

def std_parse_args():
    parser = argparse.ArgumentParser(
        description="mini search engine.py"
    )

    parser.add_argument(
        "--corpus",
        type=str,
        required=True,
        choices=CORPUS_LIST,
        help="Corpus to download."
    )

    parser.add_argument(
        "--index",
        nargs="+",
        choices=INDEX_METHODS,
        default=INDEX_METHODS,
        help=(
            f"Indexes to build. Choices: {INDEX_METHODS}. "
        ),
    )

    parser.add_argument(
        "--rank",
        nargs="+",
        choices=["jaccard", "cosine"],
        default=RANK_METHODS,
        help=f"Ranking methods to enable. Choices: {RANK_METHODS}.",
    )

    return parser.parse_args()
