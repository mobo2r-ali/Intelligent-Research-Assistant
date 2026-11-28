"""Advanced SQL search and filtering."""

import json
import math
import sqlite3
from datetime import date, datetime
from numbers import Real
from typing import Any


def normalize_date(value: date | datetime | str) -> date:
    """Normalize a date-like value into a date object."""

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError(
                f"Invalid ISO date: {value}"
            ) from exc

    raise TypeError(
        "Date must be a date, datetime, or ISO date string"
    )


def query_records(
    connection: sqlite3.Connection,
    query: str | None = None,
    source: str | None = None,
    language: str | None = None,
    content_type: str | None = None,
    category: str | None = None,
    start_date: date | datetime | str | None = None,
    end_date: date | datetime | str | None = None,
    min_score: float | None = None,
    sort_by: str = "relevance",
    descending: bool = True,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Search and filter research records directly in SQLite."""

    text_filters = {
        "query": query,
        "source": source,
        "language": language,
        "content_type": content_type,
        "category": category,
    }

    for field, value in text_filters.items():
        if value is not None and not isinstance(value, str):
            raise TypeError(f"{field} must be a string or None")

    if query is not None and not query.strip():
        return []

    if sort_by not in {"relevance", "date"}:
        raise ValueError("sort_by must be 'relevance' or 'date'")

    if not isinstance(descending, bool):
        raise TypeError("descending must be a boolean")

    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer")

    if limit <= 0:
        raise ValueError("limit must be greater than zero")

    if min_score is not None:
        if isinstance(min_score, bool) or not isinstance(min_score, Real):
            raise TypeError("min_score must be a number or None")

        if not math.isfinite(float(min_score)):
            raise ValueError("min_score must be finite")

        if not 0 <= min_score <= 1:
            raise ValueError("min_score must be between 0 and 1")

    start = (
        normalize_date(start_date)
        if start_date is not None
        else None
    )

    end = (
        normalize_date(end_date)
        if end_date is not None
        else None
    )

    if start is not None and end is not None and start > end:
        raise ValueError("start_date cannot be after end_date")

    conditions = []
    params = []

    if query is not None:
        conditions.append(
            """
            (
                title LIKE ? COLLATE NOCASE
                OR snippet LIKE ? COLLATE NOCASE
                OR content LIKE ? COLLATE NOCASE
            )
            """
        )

        search_term = f"%{query.strip()}%"
        params.extend([search_term] * 3)

    if source is not None:
        conditions.append("source = ? COLLATE NOCASE")
        params.append(source.strip())

    if language is not None:
        conditions.append("language = ? COLLATE NOCASE")
        params.append(language.strip())

    if content_type is not None:
        conditions.append("content_type = ? COLLATE NOCASE")
        params.append(content_type.strip())

    if category is not None:
        conditions.append(
            "json_extract(metadata, '$.category') = ? COLLATE NOCASE"
        )
        params.append(category.strip())

    if start is not None:
        conditions.append("published_date >= ?")
        params.append(start.isoformat())

    if end is not None:
        conditions.append("published_date <= ?")
        params.append(end.isoformat())

    if min_score is not None:
        conditions.append("relevance_score >= ?")
        params.append(float(min_score))

    sql = "SELECT * FROM research_records"

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sort_column = (
        "relevance_score"
        if sort_by == "relevance"
        else "published_date"
    )

    direction = "DESC" if descending else "ASC"

    sql += f"""
        ORDER BY
            CASE WHEN {sort_column} IS NULL THEN 1 ELSE 0 END,
            {sort_column} {direction},
            record_id ASC
        LIMIT ?
    """

    params.append(limit)

    rows = connection.execute(sql, params).fetchall()

    results = []

    for row in rows:
        record = dict(row)
        record["metadata"] = json.loads(record["metadata"])
        results.append(record)

    return results
