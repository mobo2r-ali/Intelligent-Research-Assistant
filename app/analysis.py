"""NLP analysis service for the application."""

from src.nlp.pipeline import (
    process_nlp_document,
    detect_language,
)
from src.nlp.keywords import extract_tfidf_keywords


def analyze_research_text(
    text: str,
    document_id: str = "NLP-ANALYSIS-001",
    language: str | None = None,
    top_n: int = 10,
) -> dict:
    """Analyze research text and return unified NLP results."""

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not text.strip():
        raise ValueError("text cannot be empty")

    if not isinstance(document_id, str) or not document_id.strip():
        raise ValueError("document_id must be a non-empty string")

    if language not in {None, "en", "fa", "de", "fr"}:
        raise ValueError("Unsupported language")

    if (
        not isinstance(top_n, int)
        or isinstance(top_n, bool)
        or top_n < 1
    ):
        raise ValueError("top_n must be a positive integer")

    detected_language = language or detect_language(text)

    document = {
        "document_id": document_id,
        "text": text,
        "language": detected_language,
    }

    nlp_result = process_nlp_document(document)

    keywords_df = extract_tfidf_keywords(
        documents=[text],
        top_n=top_n,
        language=detected_language,
    )

    keywords = keywords_df.to_dict(orient="records")

    for keyword in keywords:
        keyword["document_id"] = document_id

    return {
        "success": True,
        "document_id": document_id,
        "language": detected_language,
        "tokens": nlp_result["tokens"],
        "filtered_tokens": nlp_result["filtered_tokens"],
        "normalized_tokens": nlp_result["normalized_tokens"],
        "statistics": nlp_result["statistics"],
        "entities": nlp_result["entities"],
        "keywords": keywords,
    }
