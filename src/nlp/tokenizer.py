"""
Text tokenization utilities for multilingual NLP processing.
"""

from nltk.tokenize import word_tokenize, sent_tokenize


def tokenize_words(text: str) -> list[str]:
    """
    Split text into word-level tokens.

    Supports English, Persian, German, and French text.

    Args:
        text: Input text.

    Returns:
        A list of word tokens.

    Raises:
        TypeError: If text is not a string.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not text.strip():
        return []

    return word_tokenize(text)


def tokenize_sentences(text: str) -> list[str]:
    """
    Split text into sentences.

    Args:
        text: Input text.

    Returns:
        A list of sentences with surrounding whitespace removed.

    Raises:
        TypeError: If text is not a string.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not text.strip():
        return []

    sentences = sent_tokenize(text)

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def tokenize_text(text: str) -> dict:
    """
    Perform word and sentence tokenization.

    Args:
        text: Input text.

    Returns:
        Dictionary containing word and sentence tokens.
    """

    return {
        "words": tokenize_words(text),
        "sentences": tokenize_sentences(text)
    }
