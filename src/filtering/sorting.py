"""Sorting utilities for research records."""

import math
from numbers import Real

import pandas as pd

from src.filtering.filters import _validate_records


def sort_records(
    records: list[dict],
    sort_by: str = "relevance",
    descending: bool = True,
) -> list[dict]:
    """
    Sort research records by relevance score or publication date.

    Missing or invalid values are always placed at the end.
    The original records are not modified.
    """
    _validate_records(records)

    if sort_by not in {"relevance", "date"}:
        raise ValueError("sort_by must be 'relevance' or 'date'.")

    if not isinstance(descending, bool):
        raise TypeError("descending must be a boolean.")

    def get_sort_value(record):
        value = (
            record.get("relevance_score")
            if sort_by == "relevance"
            else record.get("published_date")
        )

        if sort_by == "relevance":
            if isinstance(value, bool) or not isinstance(value, Real):
                return None

            if not math.isfinite(value):
                return None

            return float(value)

        if value is None:
            return None

        try:
            parsed_date = pd.to_datetime(
                value,
                errors="coerce",
                utc=True,
            )

            if pd.isna(parsed_date):
                return None

            return parsed_date.timestamp()

        except (TypeError, ValueError, OverflowError):
            return None

    valid_records = []
    missing_records = []

    for record in records:
        sort_value = get_sort_value(record)

        if sort_value is None:
            missing_records.append(record)
        else:
            valid_records.append((record, sort_value))

    valid_records.sort(
        key=lambda item: item[1],
        reverse=descending,
    )

    return (
        [record for record, _ in valid_records]
        + missing_records
    )
