"""Lexical similarity and TF-IDF search utilities."""

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .vectorizer import transform_tfidf


def compute_cosine_similarity(matrix: csr_matrix) -> np.ndarray:
    """Calculate pairwise cosine similarity between documents."""
    if matrix.shape[0] == 0:
        raise ValueError("Matrix cannot be empty.")

    return cosine_similarity(matrix)


def search_tfidf(
    query: str,
    vectorizer: TfidfVectorizer,
    document_matrix: csr_matrix,
    document_ids: list[str],
    top_k: int = 5,
) -> pd.DataFrame:
    """Rank documents using TF-IDF cosine similarity."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    if document_matrix.shape[0] != len(document_ids):
        raise ValueError("Document IDs and matrix rows must match.")

    query_matrix = transform_tfidf([query], vectorizer)

    scores = cosine_similarity(
        query_matrix,
        document_matrix,
    ).flatten()

    ranked_indices = np.argsort(-scores, kind="stable")[:top_k]

    return pd.DataFrame([
        {
            "document_id": document_ids[index],
            "score": float(scores[index]),
            "rank": rank,
        }
        for rank, index in enumerate(ranked_indices, start=1)
    ])
