import time
import requests


GITHUB_API_URL = "https://api.github.com"


def search_github(query: str, max_results: int = 10):
    endpoint = f"{GITHUB_API_URL}/search/repositories"
    last_error = None

    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": min(max_results, 100)
    }

    headers = {
        "Accept": "application/vnd.github+json"
    }

    for attempt in range(3):
        try:
            response = requests.get(
                endpoint,
                params=params,
                headers=headers,
                timeout=45
            )

            response.raise_for_status()
            data = response.json()

            results = []

            for repo in data.get("items", []):
                results.append({
                    "title": repo.get("full_name"),
                    "url": repo.get("html_url"),
                    "snippet": repo.get("description"),
                    "source": "github",
                    "metadata": {
                        "stars": repo.get("stargazers_count"),
                        "language": repo.get("language"),
                        "updated_at": repo.get("updated_at"),
                        "topics": repo.get("topics", [])
                    }
                })

            return results

        except requests.RequestException as error:
            last_error = error
            print(
                f"GitHub attempt {attempt + 1}/3 failed: {error}"
            )

            if attempt < 2:
                time.sleep(2 ** (attempt + 1))

    raise RuntimeError(
        f"Github search failed after 3 attempts : {last_error}"
    ) from last_error

if __name__ == "__main__":

    query = "machine learning projects language:python"

    results = search_github(query, max_results=5)

    print(f"\nGitHub Query: {query}")
    print(f"Results Found: {len(results)}")
    print("-" * 60)

    for index, repo in enumerate(results, start=1):
        print(f"\n{index}. {repo['title']}")
        print(f"URL: {repo['url']}")
        print(f"Description: {repo['snippet']}")
        print(f"Stars: {repo['metadata']['stars']}")
        print(f"Language: {repo['metadata']['language']}")