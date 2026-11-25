import requests


def search_openalex(query: str, max_results: int = 5):
    url = "https://api.openalex.org/works"

    params = {
        "search": query,
        "per-page": min(max_results, 100)
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30,
            headers={"User-Agent": "IntelligentResearchAssistant/1.0"}
        )
        response.raise_for_status()

        items = response.json().get("results", [])
        results = []

        for item in items:
            authors = []

            for authorship in item.get("authorships", [])[:5]:
                author = authorship.get("author", {})
                name = author.get("display_name")

                if name:
                    authors.append(name)

            results.append({
                "title": item.get("title"),
                "url": (
                    item.get("primary_location", {}).get("landing_page_url")
                    or item.get("doi")
                ),
                "snippet": item.get("abstract"),
                "source": "openalex",
                "metadata": {
                    "publication_year": item.get("publication_year"),
                    "doi": item.get("doi"),
                    "cited_by_count": item.get("cited_by_count"),
                    "authors": authors,
                    "openalex_id": item.get("id")
                }
            })

        return results

    except Exception as error :
        raise RuntimeError(
            f"Search source failed: {error}"
        ) from error
