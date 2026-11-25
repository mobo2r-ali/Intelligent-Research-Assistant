import re
import unicodedata


def clean_extracted_text(text):
    """
    Clean and normalize extracted web content.

    Operations:
    - Normalize Unicode characters.
    - Remove unwanted control characters.
    - Normalize whitespace.
    - Remove unnecessary blank lines.

    Returns:
        str: Cleaned text, or an empty string for invalid input.
    """

    if not isinstance(text, str) or not text.strip():
        return ""

    # Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Remove invisible control characters,
    # while preserving newlines and tabs
    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Cc"
        or char in "\n\t"
    )

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Normalize spaces within lines
    lines = [
        re.sub(r"[ \t]+", " ", line).strip()
        for line in text.split("\n")
    ]

    # Remove empty lines
    lines = [
        line for line in lines
        if line
    ]

    return "\n".join(lines)
