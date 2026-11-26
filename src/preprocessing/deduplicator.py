import re

from urllib.parse import (
    urlsplit,
    urlunsplit,
    parse_qsl,
    urlencode,
)


TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
}


def normalize_url(url):
    """Normalize URLs to make duplicate detection more reliable."""
    if not isinstance(url, str) or not url.strip():
        return ""

    url = url.strip()

    try:
        parts = urlsplit(url)

        scheme = parts.scheme.lower()
        netloc = parts.netloc.lower()

        if scheme == "https" and netloc.endswith(":443"):
            netloc = netloc[:-4]
        elif scheme == "http" and netloc.endswith(":80"):
            netloc = netloc[:-3]

        query_params = [
            (key, value)
            for key, value in parse_qsl(
                parts.query,
                keep_blank_values=True,
            )
            if key.lower() not in TRACKING_PARAMS
        ]

        query = urlencode(query_params, doseq=True)
        path = parts.path.rstrip("/")

        return urlunsplit(
            (scheme, netloc, path, query, "")
        )

    except ValueError:
        return url.lower()


def normalize_text(value):
    """Normalize text for comparison."""
    if not isinstance(value, str):
        return ""

    value = value.lower().strip()
    return re.sub(r"\s+", " ", value)


def _get_completeness(record):
    """Count meaningful fields in a record."""
    count = 0

    for value in record.values():
        if value is None:
            continue

        if isinstance(value, str) and not value.strip():
            continue

        if isinstance(value, (dict, list, tuple, set)) and not value:
            continue

        count += 1

    return count


def remove_duplicate_records(records):
    """
    Remove duplicate records while retaining the most complete version.
    """
    if not isinstance(records, list):
        raise TypeError("Records must be a list.")

    for record in records:
        if not isinstance(record, dict):
            raise TypeError(
                "Every record must be a dictionary."
            )

    unique_records = {}

    for record in records:
        url_key = normalize_url(record.get("url"))

        metadata = record.get("metadata") or {}

        if not isinstance(metadata, dict):
            raise TypeError("Metadata must be a dictionary.")

        source = normalize_text(record.get("source"))
        source_id = metadata.get("source_id")

        title_key = normalize_text(record.get("title"))
        author_key = normalize_text(record.get("author"))

        if url_key:
            key = ("url", url_key)

        elif source_id:
            key = ("source_id", source, str(source_id))

        elif title_key:
            key = (
                "title_author",
                source,
                title_key,
                author_key,
            )

        else:
            key = (
                "record_id",
                record.get("record_id"),
            )

        current = record.copy()

        if key not in unique_records:
            unique_records[key] = current

        else:
            existing = unique_records[key]

            if (
                _get_completeness(current)
                > _get_completeness(existing)
            ):
                unique_records[key] = current

    return list(unique_records.values())
