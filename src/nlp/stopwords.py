"""
Multilingual stopword removal utilities.
"""

import re
import unicodedata

import stopwordsiso
from nltk.corpus import stopwords

from .tokenizer import tokenize_words


STOPWORD_SOURCES = {
    "en": "nltk",
    "de": "nltk",
    "fr": "nltk",
    "fa": "stopwordsiso",
}

NLTK_LANGUAGE_NAMES = {
    "en": "english",
    "de": "german",
    "fr": "french",
}

SUPPORTED_LANGUAGES = set(STOPWORD_SOURCES)


def normalize_token_for_matching(token: str) -> str:
    """
    Normalize a token only for stopword comparison.

    Persian character variants and ZWNJ are normalized.
    The original token is preserved in the returned results.
    """

    token = unicodedata.normalize("NFKC", token)
    token = token.casefold()

    token = token.replace("ي", "ی")
    token = token.replace("ك", "ک")
    token = token.replace("\u200c", "")

    return token


def get_stopwords(language: str) -> set[str]:
    """
    Return normalized stopwords for a supported language.
    """

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")

    if STOPWORD_SOURCES[language] == "nltk":
        words = stopwords.words(
            NLTK_LANGUAGE_NAMES[language]
        )
    else:
        words = stopwordsiso.stopwords(language)

    return {
        normalize_token_for_matching(word)
        for word in words
    }


def remove_stopwords(text: str, language: str) -> list[str]:
    """
    Remove language-specific stopwords from text.

    Standalone punctuation is removed.
    French contractions are split before stopword filtering.

    Returns:
        A list of meaningful tokens.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")

    if not text.strip():
        return []

    stop_words = get_stopwords(language)
    tokens = tokenize_words(text)

    filtered_tokens = []

    for token in tokens:

        # Remove standalone punctuation
        if not any(char.isalnum() for char in token):
            continue

        # Handle French contractions such as L'intelligence
        if language == "fr" and ("'" in token or "’" in token):
            parts = re.split(r"['’]", token)

            for part in parts:
                if not part or not any(char.isalnum() for char in part):
                    continue

                normalized = normalize_token_for_matching(part)

                if normalized not in stop_words:
                    filtered_tokens.append(part)

            continue

        normalized = normalize_token_for_matching(token)

        if normalized not in stop_words:
            filtered_tokens.append(token)

    return filtered_tokens
