RANK_METHODS = ("jaccard", "cosine")
RANK_MODULES = {
    "jaccard": "minisepy.core.rank.jaccard.JaccardRanker",
    "cosine": "minisepy.core.rank.cosine.CosineRanker",
}