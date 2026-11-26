"""
Text statistics utilities.
"""

from nltk.tokenize import word_tokenize, sent_tokenize


def calculate_text_statistics(text: str) -> dict:
    """
    Calculate basic statistics for a text document.

    Returns:
        Dictionary containing:
        character_count,
        word_count,
        sentence_count,
        unique_word_count,
        average_word_length.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    words = [
        token
        for token in word_tokenize(text)
        if any(char.isalnum() for char in token)
    ]

    sentences = sent_tokenize(text)

    normalized_words = [
        word.casefold()
        for word in words
    ]

    average_word_length = (
        sum(len(word) for word in words) / len(words)
        if words else 0
    )

    return {
        "character_count": len(text),
        "word_count": len(words),
        "sentence_count": len(sentences),
        "unique_word_count": len(set(normalized_words)),
        "average_word_length": round(average_word_length, 2)
    }
