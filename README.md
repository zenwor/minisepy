# 🔎 minisepy — Mini Search Engine.py

**minisepy** is a lightweight Python search engine framework for experimenting with information retrieval techniques, including inverted indexes, positional indexes, k-gram indexes, and ranking using TF-IDF or cosine similarity. It supports phrase queries, boolean queries, and wildcard search.

## Features

Supports Inverted Index, Positional Index and K-Gram Index; and Cosine and Jaccard Rankers.

### Corpus Support
- Download and use sample corpora for testing:
  - **Reuters** (`nltk.corpus.reuters`)
  - **Gutenberg** (`nltk.corpus.gutenberg`)
  - **Newsgroups** (`sklearn.datasets.fetch_20newsgroups`)

## Installation

```bash
git clone https://github.com/zenwor/minisepy
cd minisepy
soruce ./setup.sh
```

## Example usage
```
uv run python3 app.py --corpus reuters
```
