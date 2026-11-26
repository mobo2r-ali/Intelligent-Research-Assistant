"""TF-IDF vectorization utilities."""

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer


def create_tfidf_vectorizer(
    lowercase: bool = True,
    stop_words: str | list[str] | None = "english",
    ngram_range: tuple[int, int] = (1, 2),
    max_features: int | None = None,
    min_df: float = 1,
    max_df: float = 1.0,
) -> TfidfVectorizer:
    """Create a configurable TF-IDF vectorizer."""
    return TfidfVectorizer(
        lowercase=lowercase,
        stop_words=stop_words,
        ngram_range=ngram_range,
        max_features=max_features,
        min_df=min_df,
        max_df=max_df,
    )


def fit_tfidf(
    documents: list[str],
    vectorizer: TfidfVectorizer | None = None,
) -> tuple[TfidfVectorizer, csr_matrix]:
    """Fit a TF-IDF vectorizer and transform documents."""
    if not documents:
        raise ValueError("Documents cannot be empty.")

    if not all(isinstance(doc, str) for doc in documents):
        raise TypeError("All documents must be strings.")

    if not any(doc.strip() for doc in documents):
        raise ValueError("Documents cannot all be empty.")

    if vectorizer is None:
        vectorizer = create_tfidf_vectorizer()

    matrix = vectorizer.fit_transform(documents)
    return vectorizer, matrix


def transform_tfidf(
    documents: list[str],
    vectorizer: TfidfVectorizer,
) -> csr_matrix:
    """Transform new documents using a fitted vectorizer."""
    if not documents:
        raise ValueError("Documents cannot be empty.")

    if not all(isinstance(doc, str) for doc in documents):
        raise TypeError("All documents must be strings.")

    if not hasattr(vectorizer, "vocabulary_"):
        raise ValueError("Vectorizer must be fitted first.")

    return vectorizer.transform(documents)


def get_vocabulary(vectorizer: TfidfVectorizer) -> np.ndarray:
    """Return the fitted TF-IDF vocabulary."""
    if not hasattr(vectorizer, "vocabulary_"):
        raise ValueError("Vectorizer must be fitted first.")

    return vectorizer.get_feature_names_out()


def extract_document_keywords(
    matrix: csr_matrix,
    vectorizer: TfidfVectorizer,
    document_ids: list[str] | None = None,
    top_n: int = 10,
) -> pd.DataFrame:
    """Extract the highest TF-IDF keywords for each document."""
    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    if not hasattr(vectorizer, "vocabulary_"):
        raise ValueError("Vectorizer must be fitted first.")

    feature_names = get_vocabulary(vectorizer)

    if matrix.shape[1] != len(feature_names):
        raise ValueError("Matrix and vectorizer vocabulary do not match.")

    if document_ids is None:
        document_ids = [
            f"DOC-{i + 1:03d}" for i in range(matrix.shape[0])
        ]

    if len(document_ids) != matrix.shape[0]:
        raise ValueError("Number of document IDs must match matrix rows.")

    rows = []

    for row_index in range(matrix.shape[0]):
        scores = matrix[row_index].toarray().ravel()
        top_indices = np.argsort(scores)[::-1]
        top_indices = [
            index for index in top_indices if scores[index] > 0
        ][:top_n]

        for index in top_indices:
            rows.append({
                "document_id": document_ids[row_index],
                "keyword": feature_names[index],
                "tfidf_score": float(scores[index]),
            })

    return pd.DataFrame(
        rows,
        columns=["document_id", "keyword", "tfidf_score"],
    )
