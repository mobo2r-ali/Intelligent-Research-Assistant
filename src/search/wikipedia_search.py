import requests
from bs4 import BeautifulSoup


def search_wikipedia(query: str, max_results: int = 5):
    url = "https://en.wikipedia.org/w/api.php"

    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": min(max_results, 50),
        "format": "json"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30,
            headers={"User-Agent": "IntelligentResearchAssistant/1.0"}
        )
        response.raise_for_status()

        items = response.json()["query"]["search"]
        results = []

        for item in items:
            title = item["title"]
            snippet = BeautifulSoup(
                item.get("snippet", ""),
                "html.parser"
            ).get_text(" ", strip=True)

            results.append({
                "title": title,
                "url": "https://en.wikipedia.org/wiki/" +
                       requests.utils.quote(title.replace(" ", "_")),
                "snippet": snippet,
                "source": "wikipedia",
                "metadata": {
                    "page_id": item.get("pageid")
                }
            })

        return results

    except Exception as error :
        raise RuntimeError(
            f"Search source failed: {error}"
        ) from error
