"""
This script contains an example usage of minisepy framework, on client side.

Example usage:
    uv run python3 app.py --corpus ...
"""


from minisepy.utils import std_parse_args
from minisepy.data import download_corpus, preprocess_collection
from minisepy.core import MiniSearchEngine, MiniServer

if __name__ == "__main__":
    args = std_parse_args()
    
    # Download and preprocess the data
    unprep_corpus = download_corpus(args.corpus, limit=50, output_dir="./corpus_data/", force=True)
    corpus = preprocess_collection(unprep_corpus)
    
    # Instantiate the engine, build the indexers and instantiate rankers, and serve
    engine = MiniSearchEngine(index=args.index, rank=args.rank, collection=corpus)
    server = MiniServer(engine)
    server.serve()