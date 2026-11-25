import requests
import feedparser


def search_arxiv(query: str, max_results: int = 5):
    url = "https://export.arxiv.org/api/query"

    params = {
        "search_query": f'all:"{query}"',
        "start": 0,
        "max_results": min(max_results, 100),
        "sortBy": "relevance",
        "sortOrder": "descending"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=45,
            headers={"User-Agent": "IntelligentResearchAssistant/1.0"}
        )
        response.raise_for_status()

        feed = feedparser.parse(response.content)
        results = []

        for item in feed.entries:
            authors = [
                author.get("name")
                for author in item.get("authors", [])
            ]

            results.append({
                "title": " ".join(item.get("title", "").split()),
                "url": item.get("link"),
                "snippet": " ".join(item.get("summary", "").split()),
                "source": "arxiv",
                "metadata": {
                    "published": item.get("published"),
                    "updated": item.get("updated"),
                    "authors": authors,
                    "arxiv_id": item.get("id")
                }
            })

        return results

    except Exception as error :
        raise RuntimeError(
            f"Search source failed: {error}"
        ) from error
