"""Search history database operations."""

import json
import sqlite3
from datetime import UTC, datetime
from typing import Any


def add_search_history(
    connection: sqlite3.Connection,
    query: str,
    results_count: int = 0,
    filters: dict[str, Any] | None = None,
) -> int:
    """Store a search operation and return its ID."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")

    if isinstance(results_count, bool) or not isinstance(
        results_count, int
    ):
        raise TypeError("results_count must be an integer")

    if results_count < 0:
        raise ValueError("results_count cannot be negative")

    if filters is None:
        filters = {}

    if not isinstance(filters, dict):
        raise TypeError("filters must be a dictionary")

    searched_at = datetime.now(UTC).isoformat()

    filters_json = json.dumps(
        filters,
        ensure_ascii=False,
    )

    with connection:
        cursor = connection.execute(
            """
            INSERT INTO search_history (
                query,
                searched_at,
                results_count,
                filters
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                query.strip(),
                searched_at,
                results_count,
                filters_json,
            ),
        )

    return cursor.lastrowid


def get_search_history(
    connection: sqlite3.Connection,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Retrieve recent searches, newest first."""

    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer")

    if limit <= 0:
        raise ValueError("limit must be greater than zero")

    rows = connection.execute(
        """
        SELECT *
        FROM search_history
        ORDER BY search_id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()

    results = []

    for row in rows:
        item = dict(row)
        item["filters"] = json.loads(item["filters"])
        results.append(item)

    return results


def search_history(
    connection: sqlite3.Connection,
    query: str,
) -> list[dict[str, Any]]:
    """Search previous queries using case-insensitive matching."""

    if not isinstance(query, str):
        raise TypeError("query must be a string")

    if not query.strip():
        return []

    rows = connection.execute(
        """
        SELECT *
        FROM search_history
        WHERE query LIKE ? COLLATE NOCASE
        ORDER BY search_id DESC
        """,
        (f"%{query.strip()}%",),
    ).fetchall()

    results = []

    for row in rows:
        item = dict(row)
        item["filters"] = json.loads(item["filters"])
        results.append(item)

    return results


def delete_search_history(
    connection: sqlite3.Connection,
    search_id: int,
) -> int:
    """Delete a search history entry."""

    if isinstance(search_id, bool) or not isinstance(search_id, int):
        raise TypeError("search_id must be an integer")

    with connection:
        cursor = connection.execute(
            """
            DELETE FROM search_history
            WHERE search_id = ?
            """,
            (search_id,),
        )

    return cursor.rowcount
