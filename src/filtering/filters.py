"""Filtering utilities for research records."""

import math
from numbers import Real

import pandas as pd


def _validate_records(records: list[dict]) -> None:
    """Validate a list of research records."""
    if not isinstance(records, list):
        raise TypeError("Records must be a list.")

    if not all(isinstance(record, dict) for record in records):
        raise TypeError("Each record must be a dictionary.")


def _normalize_values(values, parameter_name: str) -> set[str]:
    """Normalize one or more string filter values."""
    if isinstance(values, str):
        values = [values]

    if not isinstance(values, (list, tuple, set)):
        raise TypeError(
            f"{parameter_name} must be a string, list, tuple, or set."
        )

    return {
        value.strip().casefold()
        for value in values
        if isinstance(value, str) and value.strip()
    }


def filter_by_date(
    records: list[dict],
    start_date=None,
    end_date=None,
) -> list[dict]:
    """Filter records by publication date."""
    _validate_records(records)

    if start_date is None and end_date is None:
        return records.copy()

    start = (
        pd.to_datetime(start_date, errors="coerce", utc=True)
        if start_date is not None
        else None
    )
    end = (
        pd.to_datetime(end_date, errors="coerce", utc=True)
        if end_date is not None
        else None
    )

    if start is not None and pd.isna(start):
        raise ValueError("Invalid start date.")

    if end is not None and pd.isna(end):
        raise ValueError("Invalid end date.")

    if start is not None and end is not None and start > end:
        raise ValueError("Start date cannot be after end date.")

    filtered = []

    for record in records:
        published_date = record.get("published_date")

        if not published_date:
            continue

        published = pd.to_datetime(
            published_date,
            errors="coerce",
            utc=True,
        )

        if pd.isna(published):
            continue

        if start is not None and published < start:
            continue

        if end is not None and published > end:
            continue

        filtered.append(record)

    return filtered


def filter_by_source(records: list[dict], sources=None) -> list[dict]:
    """Filter records by source."""
    _validate_records(records)

    if sources is None:
        return records.copy()

    normalized = _normalize_values(sources, "Sources")

    if not normalized:
        return records.copy()

    return [
        record
        for record in records
        if isinstance(record.get("source"), str)
        and record["source"].strip().casefold() in normalized
    ]


def filter_by_language(
    records: list[dict],
    languages=None,
) -> list[dict]:
    """Filter records by language."""
    _validate_records(records)

    if languages is None:
        return records.copy()

    normalized = _normalize_values(languages, "Languages")

    if not normalized:
        return records.copy()

    return [
        record
        for record in records
        if isinstance(record.get("language"), str)
        and record["language"].strip().casefold() in normalized
    ]


def filter_by_content_type(
    records: list[dict],
    content_types=None,
) -> list[dict]:
    """Filter records by content type."""
    _validate_records(records)

    if content_types is None:
        return records.copy()

    normalized = _normalize_values(content_types, "Content types")

    if not normalized:
        return records.copy()

    return [
        record
        for record in records
        if isinstance(record.get("content_type"), str)
        and record["content_type"].strip().casefold() in normalized
    ]


def filter_by_category(
    records: list[dict],
    categories=None,
) -> list[dict]:
    """Filter records by category stored in metadata."""
    _validate_records(records)

    if categories is None:
        return records.copy()

    normalized = _normalize_values(categories, "Categories")

    if not normalized:
        return records.copy()

    filtered = []

    for record in records:
        metadata = record.get("metadata")

        if not isinstance(metadata, dict):
            continue

        category = metadata.get("category")

        if (
            isinstance(category, str)
            and category.strip().casefold() in normalized
        ):
            filtered.append(record)

    return filtered


def filter_by_relevance(
    records: list[dict],
    min_score: float | None = None,
) -> list[dict]:
    """Filter records by minimum relevance score."""
    _validate_records(records)

    if min_score is None:
        return records.copy()

    if isinstance(min_score, bool) or not isinstance(min_score, Real):
        raise TypeError("Minimum score must be a numeric value.")

    if not math.isfinite(min_score) or not 0 <= min_score <= 1:
        raise ValueError("Minimum score must be between 0 and 1.")

    filtered = []

    for record in records:
        score = record.get("relevance_score")

        if isinstance(score, bool) or not isinstance(score, Real):
            continue

        if math.isfinite(score) and score >= min_score:
            filtered.append(record)

    return filtered


def filter_records(
    records: list[dict],
    start_date=None,
    end_date=None,
    sources=None,
    languages=None,
    content_types=None,
    categories=None,
    min_score: float | None = None,
) -> list[dict]:
    """Apply multiple filters to research records."""
    _validate_records(records)

    filtered = records.copy()

    filtered = filter_by_date(filtered, start_date, end_date)
    filtered = filter_by_source(filtered, sources)
    filtered = filter_by_language(filtered, languages)
    filtered = filter_by_content_type(filtered, content_types)
    filtered = filter_by_category(filtered, categories)
    filtered = filter_by_relevance(filtered, min_score)

    return filtered
