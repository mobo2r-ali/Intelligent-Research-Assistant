"""Information retrieval ranking evaluation metrics."""

import numpy as np


def precision_at_k(relevances, k: int = 3) -> float:
    """Calculate Precision@K using binary relevance."""
    if k < 1:
        raise ValueError("k must be at least 1.")

    values = np.asarray(relevances)
    if values.ndim != 1:
        raise ValueError("Relevances must be one-dimensional.")

    return float(np.mean(values[:k] > 0)) if len(values[:k]) else 0.0


def recall_at_k(relevances, k: int = 3) -> float:
    """Calculate Recall@K using binary relevance."""
    if k < 1:
        raise ValueError("k must be at least 1.")

    values = np.asarray(relevances)
    if values.ndim != 1:
        raise ValueError("Relevances must be one-dimensional.")

    total_relevant = np.sum(values > 0)

    if total_relevant == 0:
        return 0.0

    retrieved_relevant = np.sum(values[:k] > 0)

    return float(retrieved_relevant / total_relevant)


def reciprocal_rank(relevances) -> float:
    """Calculate reciprocal rank of the first relevant result."""
    values = np.asarray(relevances)

    if values.ndim != 1:
        raise ValueError("Relevances must be one-dimensional.")

    relevant_positions = np.where(values > 0)[0]

    if len(relevant_positions) == 0:
        return 0.0

    return float(1.0 / (relevant_positions[0] + 1))


def ndcg_at_k(relevances, k: int = 3) -> float:
    """Calculate Normalized Discounted Cumulative Gain@K."""
    if k < 1:
        raise ValueError("k must be at least 1.")

    values = np.asarray(relevances, dtype=float)

    if values.ndim != 1:
        raise ValueError("Relevances must be one-dimensional.")

    if np.any(values < 0):
        raise ValueError("Relevance scores cannot be negative.")

    gains = (2 ** values[:k]) - 1
    discounts = np.log2(np.arange(2, len(gains) + 2))

    dcg = np.sum(gains / discounts)

    ideal_relevances = np.sort(values)[::-1][:k]
    ideal_gains = (2 ** ideal_relevances) - 1

    ideal_dcg = np.sum(ideal_gains / discounts)

    if ideal_dcg == 0:
        return 0.0

    return float(dcg / ideal_dcg)
