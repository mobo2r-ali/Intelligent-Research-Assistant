"""Multilingual semantic embedding and search utilities."""

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

DEFAULT_MODEL_NAME = (
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)


def load_sentence_transformer(
    model_name: str = DEFAULT_MODEL_NAME,
    device: str | None = None,
):
    """Load a SentenceTransformer model lazily."""
    from sentence_transformers import SentenceTransformer

    if device is None:
        return SentenceTransformer(model_name)

    return SentenceTransformer(model_name, device=device)


def encode_documents(
    documents: list[str],
    model=None,
    model_name: str = DEFAULT_MODEL_NAME,
) -> np.ndarray:
    """Generate normalized semantic embeddings for documents."""
    if not documents:
        raise ValueError("Documents cannot be empty.")

    if not all(isinstance(doc, str) for doc in documents):
        raise TypeError("All documents must be strings.")

    if not any(doc.strip() for doc in documents):
        raise ValueError("Documents cannot all be empty.")

    if model is None:
        model = load_sentence_transformer(model_name)

    embeddings = model.encode(
        documents,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return np.asarray(embeddings, dtype=np.float32)


def semantic_search(
    query: str,
    documents: list[str],
    document_ids: list[str] | None = None,
    model=None,
    model_name: str = DEFAULT_MODEL_NAME,
    top_k: int = 5,
) -> pd.DataFrame:
    """Retrieve documents using multilingual semantic similarity."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    if not documents:
        raise ValueError("Documents cannot be empty.")

    if not all(isinstance(doc, str) for doc in documents):
        raise TypeError("All documents must be strings.")

    if not all(doc.strip() for doc in documents):
        raise ValueError("Documents cannot contain empty text.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    if document_ids is None:
        document_ids = [
            f"DOC-{i + 1:03d}" for i in range(len(documents))
        ]

    if len(document_ids) != len(documents):
        raise ValueError("Document IDs and documents must match.")

    if model is None:
        model = load_sentence_transformer(model_name)

    document_embeddings = encode_documents(
        documents,
        model=model,
    )

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    scores = cosine_similarity(
        query_embedding,
        document_embeddings,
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
