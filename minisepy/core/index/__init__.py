INDEX_METHODS = ("inverted", "positional", "kgram")
INDEX_MODULES = {
    "inverted": "minisepy.core.index.inverted.InvertedIndex",
    "positional": "minisepy.core.index.positional.PositionalIndex",
    "kgram": "minisepy.core.index.kgram.KGramIndex",
}
