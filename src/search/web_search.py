import time
from ddgs import DDGS


def search_web(query: str, max_results: int = 10):
    results = []

    for attempt in range(3):
        try:
            with DDGS(timeout=30) as ddgs:
                search_results = ddgs.text(
                    query,
                    max_results=max_results
                )

                for item in search_results:
                    results.append({
                        "title": item.get("title"),
                        "url": item.get("href"),
                        "snippet": item.get("body"),
                        "source": "web"
                    })

            return results

        except Exception as error:
            print(
                f"Web Search attempt {attempt + 1}/3 failed: {error}"
            )

            if attempt < 2:
                time.sleep(2 ** (attempt + 1))

    print("Web Search failed after 3 attempts.")
    return []


if __name__ == "__main__":

    query = "Python machine learning projects"

    data = search_web(query, max_results=5)

    print(f"\nSearch Query: {query}")
    print(f"Results Found: {len(data)}")
    print("-" * 60)

    for index, result in enumerate(data, start=1):
        print(f"\n{index}. {result['title']}")
        print(f"URL: {result['url']}")
        print(f"Snippet: {result['snippet']}")