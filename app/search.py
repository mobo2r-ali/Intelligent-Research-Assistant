"""Search services for the Streamlit application."""

from typing import Any

from src.search.search_engine import search_all
from src.ml.semantic_search import semantic_search


def build_hybrid_search_results(
    query: str,
    max_results: int = 5,
    lexical_weight: float = 0.4,
    semantic_weight: float = 0.6,
) -> dict[str, Any]:
    """
    Retrieve web results lexically and rerank them semantically.

    Both scores are calculated for the same documents and IDs.
    Semantic cosine similarity is normalized from [-1, 1] to [0, 1].
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    query = query.strip()

    if not isinstance(max_results, int) or not 1 <= max_results <= 20:
        raise ValueError("max_results must be between 1 and 20.")

    if (
        lexical_weight < 0
        or semantic_weight < 0
        or abs(lexical_weight + semantic_weight - 1.0) > 1e-9
    ):
        raise ValueError(
            "Weights must be non-negative and sum to 1."
        )

    response = search_all(
        query,
        max_results_per_source=max_results,
    )

    lexical_results = response.get("all_results", [])

    if not lexical_results:
        return {
            "query": query,
            "total_results": 0,
            "results": [],
            "source_errors": response.get("source_errors", {}),
        }

    documents = []
    document_ids = []

    for item in lexical_results:
        document_text = " ".join(
            str(item.get(field) or "")
            for field in ("title", "snippet", "content")
        ).strip()

        if not document_text:
            document_text = str(item.get("title") or "Untitled")

        documents.append(document_text)
        document_ids.append(item["id"])

    if len(document_ids) != len(set(document_ids)):
        raise ValueError("Duplicate lexical document IDs.")

    semantic_results = semantic_search(
        query=query,
        documents=documents,
        document_ids=document_ids,
        top_k=len(documents),
    )

    semantic_ids = semantic_results["document_id"].tolist()

    if len(semantic_ids) != len(set(semantic_ids)):
        raise ValueError("Duplicate semantic document IDs.")

    semantic_score_map = dict(
        zip(
            semantic_results["document_id"],
            semantic_results["score"],
        )
    )

    if set(document_ids) != set(semantic_score_map):
        raise ValueError(
            "Lexical and semantic document IDs do not match."
        )

    if semantic_results["score"].isna().any():
        raise ValueError("Missing semantic scores.")

    if not semantic_results["score"].between(-1, 1).all():
        raise ValueError("Semantic scores outside [-1, 1].")

    hybrid_results = []

    for item in lexical_results:
        lexical_score = float(item.get("relevance_score") or 0.0)

        if not 0 <= lexical_score <= 1:
            raise ValueError("Invalid lexical score.")

        semantic_score = float(semantic_score_map[item["id"]])

        normalized_semantic_score = (
            semantic_score + 1.0
        ) / 2.0

        combined_score = (
            lexical_weight * lexical_score
            + semantic_weight * normalized_semantic_score
        )

        hybrid_item = dict(item)
        hybrid_item["lexical_score"] = lexical_score
        hybrid_item["semantic_score"] = semantic_score
        hybrid_item["combined_score"] = combined_score

        hybrid_results.append(hybrid_item)

    hybrid_results.sort(
        key=lambda item: item["combined_score"],
        reverse=True,
    )

    return {
        "query": query,
        "total_results": len(hybrid_results),
        "results": hybrid_results,
        "source_errors": response.get("source_errors", {}),
    }
