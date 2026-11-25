import hashlib
import re

from datetime import datetime, timezone
from urllib.parse import urlparse


def normalize_result(result):
    if not isinstance(result, dict):
        return None

    title = result.get("title")
    url = result.get("url")

    if not title or not str(title).strip():
        return None

    if not url or not str(url).strip():
        return None

    title = " ".join(str(title).split())
    url = str(url).strip()

    result_id = hashlib.sha256(
        url.lower().encode("utf-8")
    ).hexdigest()[:16]

    metadata = result.get("metadata")

    if not isinstance(metadata, dict):
        metadata = {}

    return {
        "id": result_id,
        "title": title,
        "url": url,
        "domain": urlparse(url).netloc.lower(),
        "snippet": result.get("snippet") or "",
        "source": result.get("source") or "unknown",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "metadata": metadata
    }


def remove_duplicates(results):
    unique_results = []
    seen_urls = set()

    for result in results:
        normalized_url = (
            result.get("url", "").strip().lower().rstrip("/")
        )

        if not normalized_url or normalized_url in seen_urls:
            continue

        seen_urls.add(normalized_url)
        unique_results.append(result)

    return unique_results


def calculate_relevance(query, result):
    query_words = set(
        re.findall(r"\b\w+\b", query.lower())
    )

    if not query_words:
        return {
            "title_score": 0.0,
            "snippet_score": None,
            "relevance_score": 0.0
        }

    title_words = set(
        re.findall(
            r"\b\w+\b",
            (result.get("title") or "").lower()
        )
    )

    snippet_words = set(
        re.findall(
            r"\b\w+\b",
            (result.get("snippet") or "").lower()
        )
    )

    title_score = len(query_words & title_words) / len(query_words)

    if snippet_words:
        snippet_score = (
            len(query_words & snippet_words) / len(query_words)
        )

        relevance_score = (
            title_score * 0.6 +
            snippet_score * 0.4
        )
    else:
        snippet_score = None
        relevance_score = title_score

    return {
        "title_score": round(title_score, 4),
        "snippet_score": (
            round(snippet_score, 4)
            if snippet_score is not None
            else None
        ),
        "relevance_score": round(relevance_score, 4)
    }


def rank_results(results):
    return sorted(
        results,
        key=lambda item: item.get("relevance_score", 0),
        reverse=True
    )