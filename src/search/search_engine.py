from src.search.github_search import search_github
from src.search.wikipedia_search import search_wikipedia
from src.search.openalex_search import search_openalex
from src.search.arxiv_search import search_arxiv
from src.search.crossref_search import search_crossref

from src.search.result_processing import (
    normalize_result,
    remove_duplicates,
    calculate_relevance,
    rank_results
)


SEARCH_SOURCES = {
    "github": search_github,
    "wikipedia": search_wikipedia,
    "openalex": search_openalex,
    "arxiv": search_arxiv,
    "crossref": search_crossref
}


def validate_query(query):
    if not isinstance(query, str):
        return {
            "valid": False,
            "query": None,
            "error": "Query must be a string."
        }

    cleaned_query = " ".join(query.split())

    if not cleaned_query:
        return {
            "valid": False,
            "query": None,
            "error": "Query cannot be empty."
        }

    if len(cleaned_query) < 2:
        return {
            "valid": False,
            "query": None,
            "error": "Query must contain at least 2 characters."
        }

    return {
        "valid": True,
        "query": cleaned_query,
        "error": None
    }


def search_all(query: str, max_results_per_source: int = 5):
    """
    Search all configured sources and process the results.

    Pipeline:
    1. Validate query.
    2. Search all sources independently.
    3. Normalize results.
    4. Calculate relevance scores.
    5. Remove duplicate URLs.
    6. Rank unique results.
    """

    validation = validate_query(query)

    if not validation["valid"]:
        return {
            "query": query,
            "total_results": 0,
            "source_results": {},
            "source_errors": {},
            "all_results": [],
            "validation_error": validation["error"]
        }

    cleaned_query = validation["query"]

    raw_results = []
    source_results = {}
    source_errors = {}

    for source_name, search_function in SEARCH_SOURCES.items():

        print(f"Searching {source_name}...")

        try:
            results = search_function(
                cleaned_query,
                max_results=max_results_per_source
            )

            source_results[source_name] = []

            for result in results:
                normalized = normalize_result(result)

                if normalized is None:
                    continue

                normalized.update(
                    calculate_relevance(cleaned_query, normalized)
                )

                source_results[source_name].append(normalized)
                raw_results.append(normalized)

        except Exception as error:
            source_results[source_name] = []
            source_errors[source_name] = str(error)

            print(f"{source_name} failed: {error}")

    unique_results = remove_duplicates(raw_results)
    ranked_results = rank_results(unique_results)

    return {
        "query": cleaned_query,
        "total_results": len(ranked_results),
        "source_results": source_results,
        "source_errors": source_errors,
        "all_results": ranked_results,
        "validation_error": None
    }


if __name__ == "__main__":

    query = "Python machine learning"

    data = search_all(
        query,
        max_results_per_source=5
    )

    print("\n" + "=" * 65)
    print("INTELLIGENT RESEARCH ASSISTANT")
    print("=" * 65)

    print(f"Query: {data['query']}")
    print(f"Total Unique Results: {data['total_results']}")

    if data["validation_error"]:
        print("Validation Error:", data["validation_error"])

    print("\nRESULTS BY SOURCE")
    print("-" * 65)

    for source, results in data["source_results"].items():
        print(f"{source}: {len(results)} results")

    print("\nSOURCE ERRORS")
    print("-" * 65)

    for source, error in data["source_errors"].items():
        print(f"{source}: {error}")

    print("\nRANKED RESULTS")
    print("-" * 65)

    for index, item in enumerate(data["all_results"], start=1):
        print(f"\n{index}. {item['title']}")
        print(f"Source: {item['source']}")
        print(f"URL: {item['url']}")
        print(f"Relevance: {item['relevance_score']}")
        print(f"Snippet: {item['snippet']}")

    print("\n" + "=" * 65)