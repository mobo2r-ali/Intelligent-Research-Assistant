import requests
from requests.exceptions import RequestException


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def fetch_html(url, timeout=20):
    """
    Download HTML content from a web page.

    Returns:
        dict: Request status, final URL, HTML content and error.
    """

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=timeout
        )

        response.raise_for_status()

        content_type = response.headers.get(
            "Content-Type",
            ""
        ).lower()

        if (
            "text/html" not in content_type
            and "application/xhtml+xml" not in content_type
        ):
            return {
                "success": False,
                "url": response.url,
                "status_code": response.status_code,
                "html": None,
                "error": f"Unsupported content type: {content_type}"
            }

        html = response.text

        if not html.strip():
            return {
                "success": False,
                "url": response.url,
                "status_code": response.status_code,
                "html": None,
                "error": "Empty HTML response"
            }

        return {
            "success": True,
            "url": response.url,
            "status_code": response.status_code,
            "html": html,
            "error": None
        }

    except RequestException as error:
        return {
            "success": False,
            "url": url,
            "status_code": None,
            "html": None,
            "error": str(error)
        }
