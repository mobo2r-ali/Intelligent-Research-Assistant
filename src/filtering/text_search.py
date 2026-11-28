"""Text search utilities for research records."""

from src.filtering.filters import _validate_records
from src.filtering.sorting import sort_records


def search_records(
    records: list[dict],
    query: str,
    fields: list[str] | tuple[str, ...] | set[str] | str | None = None,
) -> list[dict]:
    """
    Search research records across selected text fields.

    Search is case-insensitive and supports partial matching.
    Results are sorted by relevance score in descending order.
    """
    _validate_records(records)

    if not isinstance(query, str):
        raise TypeError("Query must be a string.")

    query = query.strip()

    if not query:
        return []

    if fields is None:
        fields = ["title", "snippet", "content"]

    if isinstance(fields, str):
        fields = [fields]

    if not isinstance(fields, (list, tuple, set)):
        raise TypeError("Fields must be a list, tuple, or set.")

    if not fields:
        return []

    if not all(isinstance(field, str) for field in fields):
        raise TypeError("Each field must be a string.")

    normalized_query = query.casefold()
    matched_records = []

    for record in records:
        for field in fields:
            value = record.get(field)

            if (
                isinstance(value, str)
                and normalized_query in value.casefold()
            ):
                matched_records.append(record)
                break

    return sort_records(
        matched_records,
        sort_by="relevance",
        descending=True,
    )
