import math
import pandas as pd

from .date_utils import normalize_datetime


TEXT_FIELDS = [
    "title",
    "url",
    "domain",
    "source",
    "content_type",
    "snippet",
    "content",
    "author",
    "language",
]

DATETIME_FIELDS = [
    "published_date",
    "retrieved_at",
]


def is_missing(value) -> bool:
    """Check whether a value is missing or represents NaN/NaT."""
    if value is None:
        return True

    try:
        result = pd.isna(value)

        # Avoid treating arrays or other collections as scalar missing values.
        if hasattr(result, "__len__"):
            return False

        return bool(result)

    except (TypeError, ValueError):
        return False


def handle_missing_values(record: dict) -> dict:
    """
    Clean missing values and normalize standard record fields.
    """
    if not isinstance(record, dict):
        raise TypeError("Record must be a dictionary.")

    cleaned = record.copy()

    # Normalize text fields.
    for field in TEXT_FIELDS:
        value = cleaned.get(field)

        if is_missing(value):
            cleaned[field] = ""
        elif isinstance(value, str):
            cleaned[field] = value.strip()
        else:
            cleaned[field] = str(value).strip()

    # Normalize datetime fields.
    for field in DATETIME_FIELDS:
        value = cleaned.get(field)
        cleaned[field] = normalize_datetime(value)

    # Normalize relevance score.
    score = cleaned.get("relevance_score")

    if is_missing(score) or isinstance(score, bool):
        cleaned["relevance_score"] = None
    else:
        try:
            score = float(score)

            if math.isfinite(score):
                cleaned["relevance_score"] = score
            else:
                cleaned["relevance_score"] = None

        except (TypeError, ValueError, OverflowError):
            cleaned["relevance_score"] = None

    # Validate metadata.
    metadata = cleaned.get("metadata")

    if is_missing(metadata):
        cleaned["metadata"] = {}
    elif not isinstance(metadata, dict):
        raise TypeError("Metadata must be a dictionary.")
    else:
        cleaned["metadata"] = metadata.copy()

    return cleaned
