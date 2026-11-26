"""Text classification utilities."""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.pipeline import Pipeline


def create_classifier(
    ngram_range: tuple[int, int] = (1, 2),
    max_features: int | None = 5000,
    max_iter: int = 1000,
    random_state: int = 42,
) -> Pipeline:
    """Create a TF-IDF and Logistic Regression classifier."""
    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                stop_words="english",
                ngram_range=ngram_range,
                max_features=max_features,
            ),
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=max_iter,
                random_state=random_state,
            ),
        ),
    ])


def train_classifier(
    documents: list[str],
    labels: list[str],
    model: Pipeline | None = None,
) -> Pipeline:
    """Train a text classification model."""
    if not documents:
        raise ValueError("Documents cannot be empty.")

    if len(documents) != len(labels):
        raise ValueError("Documents and labels must have equal length.")

    if not all(isinstance(doc, str) and doc.strip() for doc in documents):
        raise ValueError("Documents must be non-empty strings.")

    if not all(isinstance(label, str) and label.strip() for label in labels):
        raise ValueError("Labels must be non-empty strings.")

    if len(set(labels)) < 2:
        raise ValueError("At least two classes are required.")

    if model is None:
        model = create_classifier()

    model.fit(documents, labels)
    return model


def predict_documents(
    model: Pipeline,
    documents: list[str],
    include_probabilities: bool = False,
) -> pd.DataFrame:
    """Predict categories for new documents."""
    if not documents:
        raise ValueError("Documents cannot be empty.")

    if not all(isinstance(doc, str) and doc.strip() for doc in documents):
        raise ValueError("Documents must be non-empty strings.")

    predictions = model.predict(documents)

    result = pd.DataFrame({
        "text": documents,
        "predicted_category": predictions,
    })

    if include_probabilities:
        if not hasattr(model, "predict_proba"):
            raise ValueError("Model does not support probabilities.")

        probabilities = model.predict_proba(documents)
        result["probability"] = probabilities.max(axis=1)

    return result


def evaluate_classifier(
    model: Pipeline,
    test_documents: list[str],
    true_labels: list[str],
) -> dict:
    """Evaluate a trained classifier."""
    if not test_documents:
        raise ValueError("Test documents cannot be empty.")

    if len(test_documents) != len(true_labels):
        raise ValueError("Documents and labels must have equal length.")

    predictions = model.predict(test_documents)

    labels = sorted(set(true_labels) | set(predictions))

    return {
        "accuracy": float(accuracy_score(true_labels, predictions)),
        "classification_report": classification_report(
            true_labels,
            predictions,
            labels=labels,
            output_dict=True,
            zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(
            true_labels,
            predictions,
            labels=labels,
        ),
        "labels": labels,
    }
