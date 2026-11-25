from types import SimpleNamespace
from unittest.mock import Mock, patch

import requests

from src.scraping.fetcher import fetch_html
from src.scraping.extractor import extract_main_content
from src.scraping.cleaner import clean_extracted_text
from src.scraping.pipeline import process_webpage


# --------------------------------------------------
# FETCHER TESTS
# --------------------------------------------------

@patch("src.scraping.fetcher.requests.get")
def test_fetch_html_success(mock_get):
    response = Mock()
    response.url = "https://example.com"
    response.status_code = 200
    response.headers = {"Content-Type": "text/html"}
    response.text = "<html><body>Test</body></html>"
    mock_get.return_value = response

    result = fetch_html("https://example.com")

    assert result["success"] is True
    assert result["status_code"] == 200
    assert result["html"] == response.text
    assert result["error"] is None


@patch("src.scraping.fetcher.requests.get")
def test_fetch_html_request_error(mock_get):
    mock_get.side_effect = requests.RequestException(
        "Connection failed"
    )

    result = fetch_html("https://example.com")

    assert result["success"] is False
    assert result["html"] is None
    assert "Connection failed" in result["error"]


@patch("src.scraping.fetcher.requests.get")
def test_fetch_html_unsupported_content_type(mock_get):
    response = Mock()
    response.url = "https://example.com/file.pdf"
    response.status_code = 200
    response.headers = {"Content-Type": "application/pdf"}
    response.text = "PDF content"
    mock_get.return_value = response

    result = fetch_html("https://example.com/file.pdf")

    assert result["success"] is False
    assert result["html"] is None
    assert "Unsupported content type" in result["error"]


@patch("src.scraping.fetcher.requests.get")
def test_fetch_html_empty_response(mock_get):
    response = Mock()
    response.url = "https://example.com"
    response.status_code = 200
    response.headers = {"Content-Type": "text/html"}
    response.text = "   "
    mock_get.return_value = response

    result = fetch_html("https://example.com")

    assert result["success"] is False
    assert result["html"] is None
    assert result["error"] == "Empty HTML response"


# --------------------------------------------------
# EXTRACTOR TESTS
# --------------------------------------------------

@patch("src.scraping.extractor.trafilatura.extract_metadata")
@patch("src.scraping.extractor.trafilatura.extract")
def test_extract_main_content_success(mock_extract, mock_metadata):
    mock_extract.return_value = "  Extracted article text  "
    mock_metadata.return_value = SimpleNamespace(
        title="Test Article",
        author="Test Author",
        date="2026-01-01",
        sitename="Example",
        url="https://example.com"
    )

    result = extract_main_content(
        "<html>Test</html>",
        url="https://example.com"
    )

    assert result["success"] is True
    assert result["text"] == "Extracted article text"
    assert result["title"] == "Test Article"
    assert result["author"] == "Test Author"


def test_extract_main_content_invalid_html():
    result = extract_main_content("")

    assert result["success"] is False
    assert result["text"] is None
    assert result["error"] == "Invalid or empty HTML"


@patch("src.scraping.extractor.trafilatura.extract_metadata")
@patch("src.scraping.extractor.trafilatura.extract")
def test_extract_main_content_no_content(mock_extract, mock_metadata):
    mock_extract.return_value = None
    mock_metadata.return_value = None

    result = extract_main_content("<html></html>")

    assert result["success"] is False
    assert result["text"] is None
    assert result["error"] == "No main content could be extracted"


# --------------------------------------------------
# CLEANER TESTS
# --------------------------------------------------

def test_clean_extracted_text_normalization():
    result = clean_extracted_text(
        "  Python   is great.  \n\n  AI  "
    )

    assert result== "Python is great.\nAI"


def test_clean_extracted_text_unicode():
    result = clean_extracted_text("ＡＩ　Research")

    assert result == "AI Research"


def test_clean_extracted_text_control_characters():
    result = clean_extracted_text("Python\x00 is\x01 great.")

    assert result == "Python is great."


def test_clean_extracted_text_invalid_input():
    assert clean_extracted_text("") == ""
    assert clean_extracted_text(None) == ""
    assert clean_extracted_text(123) == ""


# --------------------------------------------------
# PIPELINE TESTS
# --------------------------------------------------

@patch("src.scraping.pipeline.clean_extracted_text")
@patch("src.scraping.pipeline.extract_main_content")
@patch("src.scraping.pipeline.fetch_html")
def test_process_webpage_success(
    mock_fetch,
    mock_extract,
    mock_clean
):
    mock_fetch.return_value = {
        "success": True,
        "url": "https://example.com",
        "status_code": 200,
        "html": "<html>Test</html>",
        "error": None
    }

    mock_extract.return_value = {
        "success": True,
        "text": "Original text",
        "title": "Test Article",
        "author": "Test Author",
        "date": "2026-01-01",
        "sitename": "Example",
        "url": "https://example.com",
        "error": None
    }

    mock_clean.return_value = "Cleaned text"

    result = process_webpage("https://example.com")

    assert result["success"] is True
    assert result["title"] == "Test Article"
    assert result["text"] == "Cleaned text"
    assert result["text_length"] == len("Cleaned text")
    assert result["error"] is None


@patch("src.scraping.pipeline.fetch_html")
def test_process_webpage_fetch_failure(mock_fetch):
    mock_fetch.return_value = {
        "success": False,
        "url": "https://example.com",
        "status_code": None,
        "html": None,
        "error": "Connection failed"
    }

    result = process_webpage("https://example.com")

    assert result["success"] is False
    assert result["text"] is None
    assert "Fetch failed" in result["error"]


@patch("src.scraping.pipeline.extract_main_content")
@patch("src.scraping.pipeline.fetch_html")
def test_process_webpage_extraction_failure(
    mock_fetch,
    mock_extract
):
    mock_fetch.return_value = {
        "success": True,
        "url": "https://example.com",
        "status_code": 200,
        "html": "<html></html>",
        "error": None
    }

    mock_extract.return_value = {
        "success": False,
        "text": None,
        "title": None,
        "error": "No content"
    }

    result = process_webpage("https://example.com")

    assert result["success"] is False
    assert result["text"] is None
    assert "Extraction failed" in result["error"]


@patch("src.scraping.pipeline.clean_extracted_text")
@patch("src.scraping.pipeline.extract_main_content")
@patch("src.scraping.pipeline.fetch_html")
def test_process_webpage_empty_cleaned_text(
    mock_fetch,
    mock_extract,
    mock_clean
):
    mock_fetch.return_value = {
        "success": True,
        "url": "https://example.com",
        "status_code": 200,
        "html": "<html>Test</html>",
        "error": None
    }

    mock_extract.return_value = {
        "success": True,
        "text": "Original text",
        "title": "Test Article",
        "author": None,
        "date": None,
        "sitename": None,
        "url": "https://example.com",
        "error": None
    }

    mock_clean.return_value = ""

    result = process_webpage("https://example.com")

    assert result["success"] is False
    assert result["text"] is None
    assert result["error"] == "Cleaning produced empty content"


def test_extract_main_content_exception(monkeypatch):

    def mock_extract(*args, **kwargs):
        raise Exception("Extraction failed")

    monkeypatch.setattr(
        "src.scraping.extractor.trafilatura.extract",
        mock_extract
    )

    result = extract_main_content(
        "<html><body><p>Test content</p></body></html>",
        url="https://example.com"
    )

    assert result["success"] is False
    assert result["text"] is None
    assert result["title"] is None
    assert result["error"] == "Extraction failed"
