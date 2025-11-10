import os
import shutil
from pathlib import Path
import random

from minisepy.globals import log
from minisepy.data import DocumentCollection

def _download_reuters(limit, output_dir):
    import nltk
    nltk.download("reuters", quiet=True)
    from nltk.corpus import reuters

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    fileids = reuters.fileids()[:limit]
    files = []
    for i, fid in enumerate(fileids):
        text = reuters.raw(fid)
        out_path = Path(output_dir) / f"reuters_{i}.txt"
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
        files.append(str(out_path))
    return files

def _download_gutenberg(limit, output_dir):
    import nltk
    nltk.download("gutenberg", quiet=True)
    from nltk.corpus import gutenberg

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    fileids = gutenberg.fileids()
    random.shuffle(fileids)
    files = []
    for i, fid in enumerate(fileids[:limit]):
        text = gutenberg.raw(fid)
        out_path = Path(output_dir) / f"gutenberg_{i}.txt"
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
        files.append(str(out_path))
    return files

def _download_newsgroups(limit, output_dir):
    from sklearn.datasets import fetch_20newsgroups

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    data = fetch_20newsgroups(subset="train")
    files = []
    for i, text in enumerate(data.data[:limit]):
        out_path = Path(output_dir) / f"newsgroup_{i}.txt"
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
        files.append(str(out_path))
    return files

_CORPUS_MAP = {
    "reuters": _download_reuters,
    "gutenberg": _download_gutenberg,
    "newsgroups": _download_newsgroups,
}

def download_corpus(name: str, limit: int = 50, output_dir: str = "corpus", force: bool = False, as_collection: bool = True):
    name = name.lower()
    if name not in _CORPUS_MAP:
        raise ValueError(f"Unknown corpus '{name}'. Available: {list(_CORPUS_MAP.keys())}")

    output_path = Path(output_dir)
    files = []
    if output_path.exists() and any(output_path.iterdir()):
        if force:
            log.info(f"Force is True -- removing existing folder '{output_dir}'...")
            shutil.rmtree(output_path)

            log.info(f"Downloading '{name}' corpus (limit={limit})...")
            files = _CORPUS_MAP[name](limit=limit, output_dir=output_dir)
            log.success(f"Downloaded {len(files)} files to '{output_dir}'")

        else:
            log.warning(f"Folder '{output_dir}' already exists and is not empty. Skipping download.")
            files = [str(p) for p in output_path.glob("*.txt")]
    
    return DocumentCollection.from_file_list(files, name=name) if as_collection else files
