"""Machine learning and information retrieval utilities."""

from .classifier import (
    create_classifier,
    evaluate_classifier,
    predict_documents,
    train_classifier,
)
from .ranking import (
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from .semantic_search import (
    DEFAULT_MODEL_NAME,
    encode_documents,
    load_sentence_transformer,
    semantic_search,
)
from .similarity import (
    compute_cosine_similarity,
    search_tfidf,
)
from .vectorizer import (
    create_tfidf_vectorizer,
    extract_document_keywords,
    fit_tfidf,
    get_vocabulary,
    transform_tfidf,
)

__all__ = [
    "DEFAULT_MODEL_NAME",
    "compute_cosine_similarity",
    "create_classifier",
    "create_tfidf_vectorizer",
    "encode_documents",
    "evaluate_classifier",
    "extract_document_keywords",
    "fit_tfidf",
    "get_vocabulary",
    "load_sentence_transformer",
    "ndcg_at_k",
    "precision_at_k",
    "predict_documents",
    "recall_at_k",
    "reciprocal_rank",
    "search_tfidf",
    "semantic_search",
    "train_classifier",
    "transform_tfidf",
]
