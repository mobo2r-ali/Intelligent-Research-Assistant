from src.scraping.fetcher import fetch_html
from src.scraping.extractor import extract_main_content
from src.scraping.cleaner import clean_extracted_text


def process_webpage(url, timeout=20):
    """
    Complete webpage processing pipeline:
    Fetch -> Extract -> Clean

    Returns:
        dict: Standardized webpage processing result.
    """

    # Step 1: Fetch HTML
    fetch_result = fetch_html(
        url,
        timeout=timeout
    )

    if not fetch_result["success"]:
        return {
            "success": False,
            "url": url,
            "status_code": fetch_result["status_code"],
            "title": None,
            "text": None,
            "error": f"Fetch failed: {fetch_result['error']}"
        }

    # Step 2: Extract content
    extraction_result = extract_main_content(
        fetch_result["html"],
        url=fetch_result["url"]
    )

    if not extraction_result["success"]:
        return {
            "success": False,
            "url": fetch_result["url"],
            "status_code": fetch_result["status_code"],
            "title": extraction_result.get("title"),
            "text": None,
            "error": f"Extraction failed: {extraction_result['error']}"
        }

    # Step 3: Clean content
    cleaned_text = clean_extracted_text(
        extraction_result["text"]
    )

    if not cleaned_text:
        return {
            "success": False,
            "url": fetch_result["url"],
            "status_code": fetch_result["status_code"],
            "title": extraction_result.get("title"),
            "text": None,
            "error": "Cleaning produced empty content"
        }

    return {
        "success": True,
        "url": fetch_result["url"],
        "status_code": fetch_result["status_code"],
        "title": extraction_result.get("title"),
        "author": extraction_result.get("author"),
        "date": extraction_result.get("date"),
        "sitename": extraction_result.get("sitename"),
        "text": cleaned_text,
        "text_length": len(cleaned_text),
        "error": None
    }
