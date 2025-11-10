import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from minisepy.data import DocumentCollection

nltk.download("punkt", quiet=True)
nltk.download("stopwords", quiet=True)

STOPWORDS_EN = set(stopwords.words('english'))

def preprocess_text(text: str) -> str:
    tokens = word_tokenize(text)
    cleaned_tokens = [
        t.lower() for t in tokens
        if t.isalpha() and t.lower() not in STOPWORDS_EN
    ]
    return " ".join(cleaned_tokens)

def preprocess_collection(collection: DocumentCollection) -> DocumentCollection:
    for doc in collection.documents:
        if doc.original_content == doc.content or doc.original_content is None:
            original = doc.content  # Make a copy
            doc.original_content = original
            doc.content = preprocess_text(original)
    return collection