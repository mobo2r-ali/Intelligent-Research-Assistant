from datetime import datetime, timezone
from urllib.parse import urlparse
from uuid import uuid4


STANDARD_FIELDS = [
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
]


def create_standard_record(data: dict) -> dict:
    """
    Convert raw search or scraping data into the standard record schema.
    """
    if not isinstance(data, dict):
        raise TypeError("Input data must be a dictionary.")

    url = data.get("url") or ""

    domain = data.get("domain") or ""

    if not domain and url:
        try:
            domain = urlparse(url).netloc.lower()
        except ValueError:
            domain = ""

    source = data.get("source")

    if not source:
        source = (
            "web"
            if data.get("text") or data.get("content")
            else "unknown"
        )

    source = str(source).lower()

    content_types = {
        "github": "repository",
        "arxiv": "research_paper",
        "crossref": "research_paper",
        "openalex": "research_paper",
        "wikipedia": "article",
    }

    content_type = data.get("content_type")

    if not content_type:
        content_type = content_types.get(source, "webpage")

    metadata = data.get("metadata") or {}

    if not isinstance(metadata, dict):
        raise TypeError("Metadata must be a dictionary.")

    metadata = metadata.copy()

    if data.get("sitename"):
        metadata["sitename"] = data["sitename"]

    return {
        "record_id": str(
            data.get("record_id") or data.get("id") or uuid4()
        ),
        "title": data.get("title") or "",
        "url": url,
        "domain": domain,
        "source": source,
        "content_type": content_type,
        "snippet": data.get("snippet") or "",
        "content": data.get("content") or data.get("text") or "",
        "author": data.get("author") or "",
        "published_date": (
            data.get("published_date") or data.get("date")
        ),
        "retrieved_at": (
            data.get("retrieved_at")
            or datetime.now(timezone.utc)
        ),
        "language": data.get("language") or "",
        "relevance_score": data.get("relevance_score"),
        "metadata": metadata,
    }
