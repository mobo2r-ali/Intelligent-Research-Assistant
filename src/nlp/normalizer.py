"""
Multilingual token normalization utilities.

English: spaCy lemmatization
German: NLTK Snowball stemming
French: NLTK Snowball stemming
Persian: Original tokens are preserved.
"""

from functools import lru_cache

import spacy
from nltk.stem import SnowballStemmer


SUPPORTED_LANGUAGES = {"en", "fa", "de", "fr"}

SNOWBALL_STEMMERS = {
    "de": SnowballStemmer("german"),
    "fr": SnowballStemmer("french"),
}


@lru_cache(maxsize=1)
def _load_english_model():
    """
    Load the English spaCy model once and reuse it.
    """

    try:
        return spacy.load("en_core_web_sm")
    except OSError as error:
        raise RuntimeError(
            "spaCy model 'en_core_web_sm' is not installed."
        ) from error


def normalize_tokens(tokens: list[str], language: str) -> list[str]:
    """
    Normalize tokens according to the specified language.

    Args:
        tokens: List of input tokens.
        language: Language code (en, fa, de, fr).

    Returns:
        List of normalized tokens.

    Raises:
        TypeError: If tokens is not a list or contains non-string values.
        ValueError: If the language is unsupported.
    """

    if not isinstance(tokens, list):
        raise TypeError("tokens must be a list")

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")

    if not all(isinstance(token, str) for token in tokens):
        raise TypeError("All tokens must be strings")

    if not tokens:
        return []

    if language == "en":
        nlp = _load_english_model()
        doc = nlp(" ".join(tokens))

        return [
            token.lemma_.casefold()
            for token in doc
            if token.is_alpha
        ]

    if language in {"de", "fr"}:
        stemmer = SNOWBALL_STEMMERS[language]
        return [
            stemmer.stem(token)
            for token in tokens
        ]

    # Persian: preserve original tokens
    return tokens.copy()
