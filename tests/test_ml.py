"""Tests for the machine learning package."""

import numpy as np
import pandas as pd
import pytest

from src.ml.classifier import (
    create_classifier,
    evaluate_classifier,
    predict_documents,
    train_classifier,
)
from src.ml.ranking import (
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from src.ml.semantic_search import (
    encode_documents,
    semantic_search,
)
from src.ml.similarity import (
    compute_cosine_similarity,
    search_tfidf,
)
from src.ml.vectorizer import (
    create_tfidf_vectorizer,
    extract_document_keywords,
    fit_tfidf,
    get_vocabulary,
    transform_tfidf,
)


@pytest.fixture
def sample_documents():
    return [
        "Artificial intelligence improves scientific research.",
        "Machine learning analyzes scientific data.",
        "Deep learning recognizes complex patterns.",
        "Natural language processing understands human language.",
    ]


@pytest.fixture
def sample_ids():
    return ["DOC-001", "DOC-002", "DOC-003", "DOC-004"]


@pytest.fixture
def fitted_vectorizer(sample_documents):
    vectorizer, matrix = fit_tfidf(
        sample_documents,
        create_tfidf_vectorizer(ngram_range=(1, 2)),
    )
    return vectorizer, matrix


# -------------------------
# Vectorizer tests
# -------------------------

def test_create_vectorizer():
    vectorizer = create_tfidf_vectorizer()
    assert vectorizer.ngram_range == (1, 2)


def test_fit_tfidf(sample_documents):
    vectorizer, matrix = fit_tfidf(sample_documents)

    assert matrix.shape[0] == len(sample_documents)
    assert matrix.shape[1] > 0
    assert hasattr(vectorizer, "vocabulary_")


def test_fit_tfidf_empty_documents():
    with pytest.raises(ValueError):
        fit_tfidf([])


def test_fit_tfidf_invalid_type():
    with pytest.raises(TypeError):
        fit_tfidf(["valid text", 123])


def test_fit_tfidf_all_empty_documents():
    with pytest.raises(ValueError):
        fit_tfidf(["", "   "])


def test_transform_tfidf(fitted_vectorizer):
    vectorizer, matrix = fitted_vectorizer

    transformed = transform_tfidf(
        ["Artificial intelligence research."],
        vectorizer,
    )

    assert transformed.shape[0] == 1
    assert transformed.shape[1] == matrix.shape[1]


def test_transform_unfitted_vectorizer():
    vectorizer = create_tfidf_vectorizer()

    with pytest.raises(ValueError):
        transform_tfidf(["Some text"], vectorizer)


def test_get_vocabulary(fitted_vectorizer):
    vectorizer, matrix = fitted_vectorizer

    vocabulary = get_vocabulary(vectorizer)

    assert len(vocabulary) == matrix.shape[1]
    assert "artificial" in vocabulary


def test_get_vocabulary_unfitted():
    with pytest.raises(ValueError):
        get_vocabulary(create_tfidf_vectorizer())


def test_extract_document_keywords(
    fitted_vectorizer,
    sample_ids,
):
    vectorizer, matrix = fitted_vectorizer

    result = extract_document_keywords(
        matrix,
        vectorizer,
        sample_ids,
        top_n=3,
    )

    assert isinstance(result, pd.DataFrame)
    assert list(result.columns) == [
        "document_id",
        "keyword",
        "tfidf_score",
    ]
    assert set(result["document_id"]).issubset(set(sample_ids))
    assert len(result) <= len(sample_ids) * 3


def test_extract_keywords_invalid_top_n(fitted_vectorizer):
    vectorizer, matrix = fitted_vectorizer

    with pytest.raises(ValueError):
        extract_document_keywords(
            matrix,
            vectorizer,
            top_n=0,
        )


def test_extract_keywords_invalid_ids(fitted_vectorizer):
    vectorizer, matrix = fitted_vectorizer

    with pytest.raises(ValueError):
        extract_document_keywords(
            matrix,
            vectorizer,
            document_ids=["DOC-001"],
        )


# -------------------------
# Similarity tests
# -------------------------

def test_compute_cosine_similarity(fitted_vectorizer):
    _, matrix = fitted_vectorizer

    similarity = compute_cosine_similarity(matrix)

    assert similarity.shape == (4, 4)
    assert np.allclose(np.diag(similarity), 1.0)


def test_compute_similarity_empty_matrix():
    from scipy.sparse import csr_matrix

    with pytest.raises(ValueError):
        compute_cosine_similarity(csr_matrix((0, 3)))


def test_search_tfidf(
    fitted_vectorizer,
    sample_ids,
):
    vectorizer, matrix = fitted_vectorizer

    results = search_tfidf(
        "artificial intelligence",
        vectorizer,
        matrix,
        sample_ids,
        top_k=2,
    )

    assert len(results) == 2
    assert results.iloc[0]["document_id"] == "DOC-001"
    assert results.iloc[0]["rank"] == 1


def test_search_tfidf_empty_query(fitted_vectorizer, sample_ids):
    vectorizer, matrix = fitted_vectorizer

    with pytest.raises(ValueError):
        search_tfidf("", vectorizer, matrix, sample_ids)


def test_search_tfidf_invalid_ids(fitted_vectorizer):
    vectorizer, matrix = fitted_vectorizer

    with pytest.raises(ValueError):
        search_tfidf(
            "research",
            vectorizer,
            matrix,
            ["DOC-001"],
        )


# -------------------------
# Semantic search tests
# -------------------------

class FakeSentenceTransformer:
    """Deterministic fake embedding model for unit tests."""

    def encode(
        self,
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    ):
        mapping = {
            "artificial intelligence": [1.0, 0.0, 0.0],
            "scientific research": [0.9, 0.1, 0.0],
            "machine learning": [0.0, 1.0, 0.0],
            "natural language": [0.0, 0.0, 1.0],
        }

        embeddings = np.array(
            [mapping[text] for text in texts],
            dtype=np.float32,
        )

        if normalize_embeddings:
            norms = np.linalg.norm(
                embeddings,
                axis=1,
                keepdims=True,
            )
            embeddings = embeddings / norms

        return embeddings


def test_encode_documents():
    model = FakeSentenceTransformer()

    embeddings = encode_documents(
        ["artificial intelligence", "machine learning"],
        model=model,
    )

    assert embeddings.shape == (2, 3)
    assert embeddings.dtype == np.float32


def test_encode_documents_empty():
    with pytest.raises(ValueError):
        encode_documents([])


def test_encode_documents_invalid_type():
    with pytest.raises(TypeError):
        encode_documents(["valid", 123])


def test_semantic_search():
    model = FakeSentenceTransformer()

    results = semantic_search(
        query="artificial intelligence",
        documents=[
            "scientific research",
            "machine learning",
            "natural language",
        ],
        document_ids=["DOC-001", "DOC-002", "DOC-003"],
        model=model,
        top_k=3,
    )

    assert len(results) == 3
    assert results.iloc[0]["document_id"] == "DOC-001"
    assert results.iloc[0]["rank"] == 1


def test_semantic_search_empty_query():
    model = FakeSentenceTransformer()

    with pytest.raises(ValueError):
        semantic_search(
            "",
            ["scientific research"],
            model=model,
        )


def test_semantic_search_invalid_ids():
    model = FakeSentenceTransformer()

    with pytest.raises(ValueError):
        semantic_search(
            "artificial intelligence",
            ["scientific research", "machine learning"],
            document_ids=["DOC-001"],
            model=model,
        )


# -------------------------
# Classifier tests
# -------------------------

@pytest.fixture
def classification_data():
    documents = [
        "Artificial intelligence automates intelligent decisions.",
        "AI systems simulate human reasoning.",
        "Machine learning trains predictive models.",
        "Deep learning recognizes complex patterns.",
        "Natural language processing analyzes text.",
        "Text summarization extracts important information.",
        "Data visualization presents statistical results.",
        "Statistical analysis interprets numerical data.",
    ]

    labels = [
        "AI", "AI",
        "ML", "ML",
        "NLP", "NLP",
        "DS", "DS",
    ]

    return documents, labels


def test_create_classifier():
    model = create_classifier()

    assert model.named_steps["tfidf"] is not None
    assert model.named_steps["classifier"] is not None


def test_train_classifier(classification_data):
    documents, labels = classification_data

    model = train_classifier(documents, labels)

    assert hasattr(model, "predict")
    assert len(model.classes_) == 4


def test_train_classifier_empty():
    with pytest.raises(ValueError):
        train_classifier([], [])


def test_train_classifier_length_mismatch():
    with pytest.raises(ValueError):
        train_classifier(
            ["Document one", "Document two"],
            ["AI"],
        )


def test_train_classifier_single_class():
    with pytest.raises(ValueError):
        train_classifier(
            ["First document", "Second document"],
            ["AI", "AI"],
        )


def test_predict_documents(classification_data):
    documents, labels = classification_data

    model = train_classifier(documents, labels)

    predictions = predict_documents(
        model,
        ["Machine learning trains models."],
        include_probabilities=True,
    )

    assert len(predictions) == 1
    assert "predicted_category" in predictions.columns
    assert "probability" in predictions.columns


def test_predict_documents_empty(classification_data):
    documents, labels = classification_data
    model = train_classifier(documents, labels)

    with pytest.raises(ValueError):
        predict_documents(model, [])


def test_evaluate_classifier(classification_data):
    documents, labels = classification_data
    model = train_classifier(documents, labels)

    result = evaluate_classifier(model, documents, labels)

    assert "accuracy" in result
    assert "classification_report" in result
    assert result["confusion_matrix"].shape == (4, 4)


def test_evaluate_classifier_length_mismatch(classification_data):
    documents, labels = classification_data
    model = train_classifier(documents, labels)

    with pytest.raises(ValueError):
        evaluate_classifier(model, documents, labels[:2])


# -------------------------
# Ranking tests
# -------------------------

def test_precision_at_k():
    assert precision_at_k([2, 1, 0, 0], 3) == pytest.approx(2 / 3)


def test_recall_at_k():
    assert recall_at_k([2, 1, 0, 0], 2) == pytest.approx(1.0)


def test_recall_at_k_no_relevant_documents():
    assert recall_at_k([0, 0, 0], 3) == 0.0


def test_reciprocal_rank():
    assert reciprocal_rank([0, 2, 1]) == pytest.approx(0.5)


def test_reciprocal_rank_no_relevant_documents():
    assert reciprocal_rank([0, 0, 0]) == 0.0


def test_ndcg_at_k():
    assert ndcg_at_k([2, 2, 1], 3) == pytest.approx(1.0)


def test_ndcg_at_k_zero_relevance():
    assert ndcg_at_k([0, 0, 0], 3) == 0.0


def test_ranking_invalid_k():
    with pytest.raises(ValueError):
        precision_at_k([1, 0], 0)


def test_ndcg_negative_relevance():
    with pytest.raises(ValueError):
        ndcg_at_k([2, -1, 0], 3)
