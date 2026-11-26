"""
Named Entity Recognition (NER) utilities.

NER is currently supported for English using spaCy.
"""

from functools import lru_cache

import spacy


SUPPORTED_LANGUAGES = {"en", "fa", "de", "fr"}


@lru_cache(maxsize=1)
def _load_ner_model():
    """Load the English spaCy model once."""

    try:
        return spacy.load("en_core_web_sm")
    except OSError as error:
        raise RuntimeError(
            "spaCy model 'en_core_web_sm' is not installed."
        ) from error


def extract_entities(
    text: str,
    language: str = "en",
    document_id: int | str | None = None
) -> list[dict]:
    """
    Extract named entities from English text.

    Non-English documents are skipped because the configured
    spaCy model supports English only.

    Returns:
        A list of dictionaries containing:
        document_id, entity, label, description.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")

    if document_id is not None and (
        not isinstance(document_id, (int, str))
        or isinstance(document_id, bool)
    ):
        raise TypeError("document_id must be an integer or string")

    if not text.strip():
        return []

    if language != "en":
        return []

    nlp = _load_ner_model()
    doc = nlp(text)

    return [
        {
            "document_id": document_id,
            "entity": entity.text,
            "label": entity.label_,
            "description": spacy.explain(entity.label_) or ""
        }
        for entity in doc.ents
    ]
