import requests


def search_crossref(query: str, max_results: int = 5):
    url = "https://api.crossref.org/works"

    params = {
        "query": query,
        "rows": min(max_results, 100),
        "select": "DOI,title,author,published,URL,type"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30,
            headers={"User-Agent": "IntelligentResearchAssistant/1.0"}
        )
        response.raise_for_status()

        items = response.json()["message"]["items"]
        results = []

        for item in items:
            authors = []

            for author in item.get("author", [])[:5]:
                name = " ".join(filter(None, [
                    author.get("given"),
                    author.get("family")
                ]))

                if name:
                    authors.append(name)

            titles = item.get("title", [])
            title = titles[0] if titles else None

            published = item.get("published", {}).get("date-parts", [])
            publication_date = published[0] if published else None

            results.append({
                "title": title,
                "url": item.get("URL"),
                "snippet": None,
                "source": "crossref",
                "metadata": {
                    "doi": item.get("DOI"),
                    "authors": authors,
                    "publication_date": publication_date,
                    "type": item.get("type")
                }
            })

        return results

    except Exception as error :
        raise RuntimeError(
            f"Search source failed: {error}"
        ) from error