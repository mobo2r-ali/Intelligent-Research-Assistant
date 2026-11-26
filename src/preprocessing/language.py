from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

from .cleaner import is_missing


# Make language detection deterministic.
DetectorFactory.seed = 0


def detect_language(text: str, min_chars: int = 20) -> str:
    """
    Detect the language of a text.

    Returns an ISO language code such as en, fa, de, or fr.
    Returns an empty string when the text is too short or detection fails.
    """
    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    if not isinstance(min_chars, int) or isinstance(min_chars, bool):
        raise ValueError("min_chars must be a positive integer.")

    if min_chars < 1:
        raise ValueError("min_chars must be a positive integer.")

    text = text.strip()

    if not text or len(text) < min_chars:
        return ""

    try:
        return detect(text)
    except LangDetectException:
        return ""


def add_language_detection(record: dict) -> dict:
    """Add a detected language when the record has no language."""
    if not isinstance(record, dict):
        raise TypeError("Record must be a dictionary.")

    result = record.copy()
    language = result.get("language")

    if is_missing(language) or (
        isinstance(language, str) and not language.strip()
    ):
        text = result.get("content") or result.get("snippet") or ""
        result["language"] = detect_language(text)

    elif isinstance(language, str):
        result["language"] = language.strip().lower()

    else:
        raise TypeError("Language must be a string.")

    return result
