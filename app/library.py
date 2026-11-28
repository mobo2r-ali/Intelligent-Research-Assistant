"""Library storage services for the Streamlit application."""

from typing import Any

from app.config import DATABASE_PATH

from src.database import (
    get_connection,
    initialize_database,
    insert_record,
)


def prepare_library_record(result: dict[str, Any]) -> dict[str, Any]:
    """Convert a hybrid search result into a database record."""

    if not isinstance(result, dict):
        raise TypeError("result must be a dictionary")

    record_id = result.get("id") or result.get("record_id")
    title = result.get("title")

    if not isinstance(record_id, str) or not record_id.strip():
        raise ValueError("Search result must have a valid ID")

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Search result must have a valid title")

    metadata = result.get("metadata") or {}

    if not isinstance(metadata, dict):
        metadata = {"original_metadata": metadata}

    metadata = dict(metadata)

    for field in (
        "lexical_score",
        "semantic_score",
        "combined_score",
    ):
        if result.get(field) is not None:
            metadata[field] = result[field]

    relevance_score = result.get("combined_score")

    if relevance_score is None:
        relevance_score = result.get("relevance_score")

    return {
        "record_id": record_id.strip(),
        "title": title.strip(),
        "url": result.get("url"),
        "domain": result.get("domain"),
        "source": result.get("source"),
        "content_type": result.get("content_type"),
        "snippet": result.get("snippet"),
        "content": result.get("content"),
        "author": result.get("author"),
        "published_date": result.get("published_date"),
        "retrieved_at": result.get("retrieved_at"),
        "language": result.get("language"),
        "relevance_score": relevance_score,
        "metadata": metadata,
    }


def save_library_record(result: dict[str, Any]) -> dict[str, Any]:
    """Save a search result to the research library."""

    connection = None

    try:
        record = prepare_library_record(result)

        connection = get_connection(DATABASE_PATH)
        initialize_database(connection)

        inserted = insert_record(connection, record)

        if not inserted:
            return {
                "success": True,
                "saved": False,
                "already_saved": True,
                "record_id": record["record_id"],
                "message": "This research record is already in your library.",
            }

        return {
            "success": True,
            "saved": True,
            "already_saved": False,
            "record_id": record["record_id"],
            "message": "Research record saved successfully.",
        }

    except Exception as error:
        return {
            "success": False,
            "saved": False,
            "already_saved": False,
            "record_id": None,
            "message": str(error),
        }

    finally:
        if connection is not None:
            connection.close()
