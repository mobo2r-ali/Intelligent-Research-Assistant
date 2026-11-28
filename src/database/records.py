"""CRUD operations for research records."""

import json
import math
import sqlite3
from datetime import date, datetime
from numbers import Real
from typing import Any

RECORD_FIELDS = (
    "record_id",
    "title",
    "url",
    "domain",
    "source",
    "content_type",
    "snippet",
    "content",
    "author",
    "published_date",
    "retrieved_at",
    "language",
    "relevance_score",
    "metadata",
)

UPDATABLE_FIELDS = set(RECORD_FIELDS) - {
    "record_id",
}


def serialize_db_value(value: Any) -> Any:
    """Convert date and datetime objects to ISO strings."""
    if isinstance(value, (datetime, date)):
        return value.isoformat()

    return value


def _validate_score(score: Any) -> None:
    """Validate a relevance score."""
    if score is None:
        return

    if isinstance(score, bool) or not isinstance(score, Real):
        raise TypeError("relevance_score must be a number or None")

    if not math.isfinite(float(score)):
        raise ValueError("relevance_score must be finite")

    if not 0 <= score <= 1:
        raise ValueError("relevance_score must be between 0 and 1")


def _prepare_record(record: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize a research record."""
    if not isinstance(record, dict):
        raise TypeError("record must be a dictionary")

    unknown_fields = set(record) - set(RECORD_FIELDS)

    if unknown_fields:
        raise ValueError(
            f"Unknown record fields: {sorted(unknown_fields)}"
        )

    prepared = {
        field: record.get(field)
        for field in RECORD_FIELDS
    }

    for field in ("record_id", "title"):
        value = prepared[field]

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string")

        prepared[field] = value.strip()

    if prepared["metadata"] is None:
        prepared["metadata"] = {}

    if not isinstance(prepared["metadata"], dict):
        raise TypeError("metadata must be a dictionary")

    _validate_score(prepared["relevance_score"])

    for field, value in prepared.items():
        if field == "metadata":
            prepared[field] = json.dumps(
                value,
                ensure_ascii=False,
            )
        elif field == "relevance_score" and value is not None:
            prepared[field] = float(value)
        else:
            prepared[field] = serialize_db_value(value)

    return prepared


def _row_to_record(row: sqlite3.Row | None) -> dict[str, Any] | None:
    """Convert a database row into a Python dictionary."""
    if row is None:
        return None

    record = dict(row)
    record["metadata"] = json.loads(record["metadata"])

    return record


def insert_record(
    connection: sqlite3.Connection,
    record: dict[str, Any],
) -> bool:
    """
    Insert a research record.

    Return False if the record_id already exists.
    Existing records are never silently replaced.
    """
    prepared = _prepare_record(record)

    columns = ", ".join(RECORD_FIELDS)
    placeholders = ", ".join("?" for _ in RECORD_FIELDS)

    sql = f"""
        INSERT INTO research_records ({columns})
        VALUES ({placeholders})
        ON CONFLICT(record_id) DO NOTHING
    """

    with connection:
        cursor = connection.execute(
            sql,
            [prepared[field] for field in RECORD_FIELDS],
        )

    return cursor.rowcount == 1


def get_record(
    connection: sqlite3.Connection,
    record_id: str,
) -> dict[str, Any] | None:
    """Retrieve one research record by ID."""
    if not isinstance(record_id, str):
        raise TypeError("record_id must be a string")

    row = connection.execute(
        """
        SELECT *
        FROM research_records
        WHERE record_id = ?
        """,
        (record_id,),
    ).fetchone()

    return _row_to_record(row)


def get_records(
    connection: sqlite3.Connection,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Retrieve research records."""
    if limit is not None:
        if isinstance(limit, bool) or not isinstance(limit, int):
            raise TypeError("limit must be an integer or None")

        if limit <= 0:
            raise ValueError("limit must be greater than zero")

    sql = """
        SELECT *
        FROM research_records
        ORDER BY record_id ASC
    """

    params = ()

    if limit is not None:
        sql += " LIMIT ?"
        params = (limit,)

    rows = connection.execute(sql, params).fetchall()

    return [_row_to_record(row) for row in rows]


def update_record(
    connection: sqlite3.Connection,
    record_id: str,
    updates: dict[str, Any],
) -> bool:
    """Update an existing record using an explicit field whitelist."""
    if not isinstance(record_id, str) or not record_id.strip():
        raise ValueError("record_id must be a non-empty string")

    if not isinstance(updates, dict):
        raise TypeError("updates must be a dictionary")

    if not updates:
        raise ValueError("updates cannot be empty")

    invalid_fields = set(updates) - UPDATABLE_FIELDS

    if invalid_fields:
        raise ValueError(
            f"Invalid update fields: {sorted(invalid_fields)}"
        )

    prepared = {}

    for field, value in updates.items():
        if field == "metadata":
            if not isinstance(value, dict):
                raise TypeError("metadata must be a dictionary")

            prepared[field] = json.dumps(
                value,
                ensure_ascii=False,
            )

        elif field == "relevance_score":
            _validate_score(value)
            prepared[field] = (
                float(value) if value is not None else None
            )

        elif field == "title":
            if not isinstance(value, str) or not value.strip():
                raise ValueError("title must be a non-empty string")

            prepared[field] = value.strip()

        else:
            prepared[field] = serialize_db_value(value)

    assignments = ", ".join(
        f"{field} = ?" for field in prepared
    )

    sql = f"""
        UPDATE research_records
        SET {assignments}
        WHERE record_id = ?
    """

    with connection:
        cursor = connection.execute(
            sql,
            [*prepared.values(), record_id],
        )

    return cursor.rowcount == 1


def delete_record(
    connection: sqlite3.Connection,
    record_id: str,
) -> int:
    """Delete a research record and return the affected row count."""
    if not isinstance(record_id, str):
        raise TypeError("record_id must be a string")

    with connection:
        cursor = connection.execute(
            """
            DELETE FROM research_records
            WHERE record_id = ?
            """,
            (record_id,),
        )

    return cursor.rowcount
