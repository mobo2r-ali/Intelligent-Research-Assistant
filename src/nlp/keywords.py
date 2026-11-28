"""
TF-IDF keyword extraction utilities.
"""

import re

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from src.nlp.stopwords import get_stopwords


def _persian_tokenizer(text: str) -> list[str]:
    """Tokenize Persian text while preserving zero-width non-joiners."""

    return re.findall(
        r"[\w\u200c]+",
        text,
        flags=re.UNICODE
    )


def extract_tfidf_keywords(
    documents: list[str],
    top_n: int = 5,
    stop_words: str | None = "english",
    ngram_range: tuple[int, int] = (1, 2),
    language: str | None = None
) -> pd.DataFrame:
    """
    Extract TF-IDF keywords from documents.

    Persian documents use a custom tokenizer that preserves ZWNJ
    and removes Persian stopwords.
    Other languages use the default scikit-learn tokenizer.
    """

    if not isinstance(documents, list):
        raise TypeError("documents must be a list")

    if not documents:
        raise ValueError("documents cannot be empty")

    if not all(isinstance(doc, str) for doc in documents):
        raise TypeError("all documents must be strings")

    if (
        not isinstance(top_n, int)
        or isinstance(top_n, bool)
        or top_n < 1
    ):
        raise ValueError("top_n must be a positive integer")

    if stop_words not in {"english", None}:
        raise ValueError("stop_words must be 'english' or None")

    if language not in {None, "en", "fa", "de", "fr"}:
        raise ValueError(f"Unsupported language: {language}")

    if (
        not isinstance(ngram_range, tuple)
        or len(ngram_range) != 2
        or not all(
            isinstance(value, int) and not isinstance(value, bool)
            for value in ngram_range
        )
    ):
        raise TypeError("ngram_range must be a tuple of two integers")

    min_n, max_n = ngram_range

    if min_n < 1 or max_n < min_n:
        raise ValueError("Invalid ngram_range")

    if not any(doc.strip() for doc in documents):
        raise ValueError("documents contain no usable text")

    vectorizer_options = {
        "stop_words": stop_words,
        "ngram_range": ngram_range
    }

    if language == "fa":
        persian_stopwords = get_stopwords("fa")

        def persian_tokenizer_without_stopwords(text: str) -> list[str]:
            tokens = _persian_tokenizer(text)

            return [
                token for token in tokens
                if token not in persian_stopwords
            ]

        vectorizer_options.update({
            "tokenizer": persian_tokenizer_without_stopwords,
            "token_pattern": None,
            "lowercase": False,
            "stop_words": None
        })

    vectorizer = TfidfVectorizer(**vectorizer_options)

    try:
        matrix = vectorizer.fit_transform(documents)
    except ValueError as error:
        raise ValueError(
            "Unable to extract TF-IDF keywords from documents"
        ) from error

    feature_names = vectorizer.get_feature_names_out()

    results = []

    for document_index in range(matrix.shape[0]):
        scores = matrix[document_index].toarray().flatten()

        top_indices = sorted(
            range(len(scores)),
            key=lambda index: (
                -scores[index],
                feature_names[index]
            )
        )

        selected_indices = [
            index
            for index in top_indices
            if scores[index] > 0
        ][:top_n]

        for index in selected_indices:
            results.append({
                "document_id": document_index + 1,
                "keyword": feature_names[index],
                "tfidf_score": round(float(scores[index]), 4)
            })

    return pd.DataFrame(
        results,
        columns=["document_id", "keyword", "tfidf_score"]
    )
