"""
Main NLP processing pipeline.

Combines tokenization, stopword removal, token normalization,
text statistics, keyword extraction, and named entity recognition.
"""

import pandas as pd

from src.preprocessing.language import detect_language

from .tokenizer import tokenize_words
from .stopwords import remove_stopwords
from .normalizer import normalize_tokens
from .keywords import extract_tfidf_keywords
from .ner import extract_entities
from .statistics import calculate_text_statistics


SUPPORTED_LANGUAGES = {"en", "fa", "de", "fr"}

KEYWORD_COLUMNS = [
    "document_id",
    "language",
    "keyword",
    "tfidf_score"
]

ENTITY_COLUMNS = [
    "document_id",
    "entity",
    "label",
    "description"
]


def _validate_document(document: dict) -> None:
    """Validate a single document."""

    if not isinstance(document, dict):
        raise TypeError("document must be a dictionary")

    if "text" not in document:
        raise ValueError("document must contain a text field")

    if not isinstance(document["text"], str):
        raise TypeError("document text must be a string")

    if not document["text"].strip():
        raise ValueError("document text cannot be empty")

    document_id = document.get("document_id")

    if (
        not isinstance(document_id, (int, str))
        or isinstance(document_id, bool)
    ):
        raise TypeError("document_id must be an integer or string")

    if isinstance(document_id, str) and not document_id.strip():
        raise ValueError("document_id cannot be empty")

    language = document.get("language")

    if language is not None:
        if not isinstance(language, str):
            raise TypeError("language must be a string")

        language = language.strip().lower()

        if language not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language: {language}")


def process_nlp_document(document: dict) -> dict:
    """
    Process one document through the NLP pipeline.

    An explicit language field is recommended for short documents.
    """

    _validate_document(document)

    document_id = document["document_id"]
    text = document["text"]

    supplied_language = document.get("language")

    if isinstance(supplied_language, str) and supplied_language.strip():
        language = supplied_language.strip().lower()
    else:
        language = detect_language(text)

    if not language:
        raise ValueError(
            "Unable to detect document language. "
            "Provide an explicit language field."
        )

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")

    tokens = tokenize_words(text)

    filtered_tokens = remove_stopwords(
        text,
        language
    )

    normalized_tokens = normalize_tokens(
        filtered_tokens,
        language
    )

    statistics = calculate_text_statistics(text)

    entities = extract_entities(
        text,
        language=language,
        document_id=document_id
    )

    return {
        "document_id": document_id,
        "language": language,
        "tokens": tokens,
        "filtered_tokens": filtered_tokens,
        "normalized_tokens": normalized_tokens,
        "statistics": statistics,
        "entities": entities
    }


def extract_document_entities(document: dict) -> list[dict]:
    """Extract entities from one document."""

    result = process_nlp_document(document)
    return result["entities"]


def process_nlp_collection(
    documents: list[dict],
    top_n: int = 5
) -> dict:
    """
    Process a collection of documents.

    TF-IDF keyword extraction is performed separately for each language.
    """

    if not isinstance(documents, list):
        raise TypeError("documents must be a list")

    if not documents:
        raise ValueError("documents cannot be empty")

    if (
        not isinstance(top_n, int)
        or isinstance(top_n, bool)
        or top_n < 1
    ):
        raise ValueError("top_n must be a positive integer")

    processed_documents = []

    document_ids = set()

    for document in documents:
        _validate_document(document)

        document_id = document["document_id"]

        if document_id in document_ids:
            raise ValueError(
                f"Duplicate document_id: {document_id}"
            )

        document_ids.add(document_id)

        processed_documents.append(
            process_nlp_document(document)
        )

    keyword_rows = []
    entity_rows = []

    # Group documents by language.
    language_groups = {}

    for document in processed_documents:
        language_groups.setdefault(
            document["language"], []
        ).append(document)

        entity_rows.extend(document["entities"])

    # Extract keywords independently for each language.
    for language, group in language_groups.items():

        texts = [
            " ".join(document["normalized_tokens"])
            for document in group
        ]

        if not any(text.strip() for text in texts):
            continue

        try:
            keywords = extract_tfidf_keywords(
                texts,
                top_n=top_n,
                stop_words=None,
                ngram_range=(1, 2),
                language=language
            )

        except ValueError:
            # Some language groups may have no usable vocabulary.
            continue

        for row in keywords.to_dict(orient="records"):
            local_document_id = row["document_id"]

            original_document = group[local_document_id - 1]

            keyword_rows.append({
                "document_id": original_document["document_id"],
                "language": language,
                "keyword": row["keyword"],
                "tfidf_score": row["tfidf_score"]
            })

    keywords_df = pd.DataFrame(
        keyword_rows,
        columns=KEYWORD_COLUMNS
    )

    entities_df = pd.DataFrame(
        entity_rows,
        columns=ENTITY_COLUMNS
    )

    return {
        "documents": processed_documents,
        "keywords": keywords_df,
        "entities": entities_df
    }
