import trafilatura


def extract_main_content(html, url=None):
    """
    Extract the main readable content and metadata from HTML.

    Returns:
        dict: Extracted text, metadata and extraction status.
    """

    if not isinstance(html, str) or not html.strip():
        return {
            "success": False,
            "text": None,
            "title": None,
            "error": "Invalid or empty HTML"
        }

    try:
        extracted_text = trafilatura.extract(
            html,
            url=url,
            include_comments=False,
            include_tables=True,
            include_links=False,
            output_format="txt"
        )

        metadata = trafilatura.extract_metadata(
            html,
            default_url=url
        )

        if not extracted_text or not extracted_text.strip():
            return {
                "success": False,
                "text": None,
                "title": getattr(metadata, "title", None),
                "error": "No main content could be extracted"
            }

        return {
            "success": True,
            "text": extracted_text.strip(),
            "title": getattr(metadata, "title", None),
            "author": getattr(metadata, "author", None),
            "date": getattr(metadata, "date", None),
            "sitename": getattr(metadata, "sitename", None),
            "url": getattr(metadata, "url", None) or url,
            "error": None
        }

    except Exception as error:
        return {
            "success": False,
            "text": None,
            "title": None,
            "error": str(error)
        }
