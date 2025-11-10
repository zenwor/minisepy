# 🔎 minisepy — Mini Search Engine.py

**minisepy** is a lightweight Python search engine framework for experimenting with information retrieval techniques. 

Originally developed as homework project at Faculty of Computing, University Union.

## Features

- Supports Inverted Index, Positional Index and K-Gram Index
- Supports Cosine and Jaccard Ranker.
- Has a nice-looking, flexible CLI (pro tip: zoom out a bit)
- Extremely modular

### Corpus Support
- For testing purposes, following corpuses are supported:
  - **Reuters** (`nltk.corpus.reuters`)
  - **Gutenberg** (`nltk.corpus.gutenberg`)
  - **Newsgroups** (`sklearn.datasets.fetch_20newsgroups`)

## Installation

```bash
git clone https://github.com/zenwor/minisepy
cd minisepy
source ./setup.sh
```

## Example usage
**minisepy** comes as a package, meaning that the `app.py` is a simple, client-side program. It is convenient to run the aforementioned script using command line arguments

```bash
# Run with all in indexers and rankers
uv run python3 app.py --corpus reuters
```

```bash
# Run with specific indexers and rankers
uv run python3 app.py --corpus reuters --index inverted --rank jaccard
```

In fact, it is enough to do:
```python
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
    server.serve()  # and enjoy the CLI! :)
```