"""
N-gram extraction and frequency analysis utilities.
"""

import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer


def _validate_documents(documents):
    """Validate a collection of text documents."""

    if not isinstance(documents, list):
        raise TypeError("documents must be a list")

    if not documents:
        raise ValueError("documents cannot be empty")

    if not all(isinstance(doc, str) for doc in documents):
        raise TypeError("All documents must be strings")


def _validate_ngram_range(ngram_range):
    """Validate the N-gram range."""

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


def _build_ngram_matrix(documents, ngram_range, stop_words):
    """Build a document-term matrix using CountVectorizer."""

    _validate_documents(documents)
    _validate_ngram_range(ngram_range)

    if stop_words not in {"english", None}:
        raise ValueError("stop_words must be 'english' or None")

    if not any(doc.strip() for doc in documents):
        raise ValueError("No valid text available for N-gram extraction")

    vectorizer = CountVectorizer(
        ngram_range=ngram_range,
        stop_words=stop_words
    )

    try:
        matrix = vectorizer.fit_transform(documents)
    except ValueError as error:
        raise ValueError(
            "Unable to extract N-grams. Check document content and stopwords."
        ) from error

    return vectorizer, matrix


def get_ngram_frequencies(
    documents: list[str],
    ngram_range: tuple[int, int] = (1, 1),
    top_n: int = 10,
    stop_words: str | None = "english"
) -> pd.DataFrame:
    """
    Calculate the total frequency of each N-gram.

    Returns a DataFrame with:
        ngram, frequency
    """

    if not isinstance(top_n, int) or isinstance(top_n, bool):
        raise TypeError("top_n must be an integer")

    if top_n < 1:
        raise ValueError("top_n must be greater than zero")

    vectorizer, matrix = _build_ngram_matrix(
        documents,
        ngram_range,
        stop_words
    )

    frequencies = matrix.sum(axis=0).A1
    ngrams = vectorizer.get_feature_names_out()

    results = pd.DataFrame({
        "ngram": ngrams,
        "frequency": frequencies
    })

    return (
        results
        .sort_values(
            by=["frequency", "ngram"],
            ascending=[False, True]
        )
        .head(top_n)
        .reset_index(drop=True)
    )


def get_ngram_statistics(
    documents: list[str],
    ngram_range: tuple[int, int] = (1, 1),
    stop_words: str | None = "english"
) -> pd.DataFrame:
    """
    Calculate total and document frequency for each N-gram.

    Returns a DataFrame with:
        ngram, total_frequency, document_frequency
    """

    vectorizer, matrix = _build_ngram_matrix(
        documents,
        ngram_range,
        stop_words
    )

    total_frequency = matrix.sum(axis=0).A1
    document_frequency = (matrix > 0).sum(axis=0).A1
    ngrams = vectorizer.get_feature_names_out()

    results = pd.DataFrame({
        "ngram": ngrams,
        "total_frequency": total_frequency,
        "document_frequency": document_frequency
    })

    return (
        results
        .sort_values(
            by=["total_frequency", "ngram"],
            ascending=[False, True]
        )
        .reset_index(drop=True)
    )
