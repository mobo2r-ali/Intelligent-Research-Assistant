import pytest
from datetime import datetime, timezone

from src.preprocessing import (
    STANDARD_FIELDS,
    create_standard_record,
    handle_missing_values,
    normalize_datetime,
    detect_language,
    add_language_detection,
    normalize_url,
    remove_duplicate_records,
    preprocess_record,
    preprocess_records,
)


# --------------------------------------------------
# 1. Standard Record Tests
# --------------------------------------------------

def test_create_standard_record():
    data = {
        "title": "Machine Learning",
        "url": "https://github.com/example/project",
        "source": "github",
    }

    result = create_standard_record(data)

    assert set(result.keys()) == set(STANDARD_FIELDS)
    assert result["source"] == "github"
    assert result["content_type"] == "repository"
    assert result["domain"] == "github.com"
    assert isinstance(result["record_id"], str)


def test_create_standard_record_invalid_input():
    with pytest.raises(TypeError):
        create_standard_record("invalid")


def test_create_standard_record_scraping_data():
    data = {
        "title": "Python Documentation",
        "url": "https://docs.python.org/3/",
        "sitename": "Python Documentation",
        "text": "Python is a programming language.",
    }

    result = create_standard_record(data)

    assert result["source"] == "web"
    assert result["content_type"] == "webpage"
    assert result["metadata"]["sitename"] == "Python Documentation"


# --------------------------------------------------
# 2. Missing Values Tests
# --------------------------------------------------

def test_handle_missing_values():
    record = {
        "title": None,
        "url": "  https://example.com  ",
        "snippet": "   ",
        "content": None,
        "published_date": None,
        "retrieved_at": None,
        "relevance_score": float("nan"),
        "metadata": None,
    }

    result = handle_missing_values(record)

    assert result["title"] == ""
    assert result["url"] == "https://example.com"
    assert result["snippet"] == ""
    assert result["content"] == ""
    assert result["published_date"] is None
    assert result["retrieved_at"] is None
    assert result["relevance_score"] is None
    assert result["metadata"] == {}


def test_handle_missing_values_preserves_zero_score():
    record = {"relevance_score": 0.0}

    result = handle_missing_values(record)

    assert result["relevance_score"] == 0.0


def test_handle_missing_values_converts_score():
    record = {"relevance_score": "0.95"}

    result = handle_missing_values(record)

    assert result["relevance_score"] == 0.95


def test_handle_missing_values_rejects_infinite_score():
    record = {"relevance_score": float("inf")}

    result = handle_missing_values(record)

    assert result["relevance_score"] is None


def test_handle_missing_values_invalid_record():
    with pytest.raises(TypeError):
        handle_missing_values("invalid")


def test_handle_missing_values_invalid_metadata():
    with pytest.raises(TypeError):
        handle_missing_values({"metadata": "invalid"})


# --------------------------------------------------
# 3. Date Normalization Tests
# --------------------------------------------------

def test_normalize_datetime():
    result = normalize_datetime("2026-11-25")

    assert result == datetime(
        2026, 11, 25, tzinfo=timezone.utc
    )


def test_normalize_datetime_invalid():
    assert normalize_datetime("invalid-date") is None


def test_normalize_datetime_missing():
    assert normalize_datetime(None) is None


def test_normalize_datetime_timezone():
    result = normalize_datetime("2026-11-25T12:00:00+03:30")

    assert result == datetime(
        2026, 11, 25, 8, 30, tzinfo=timezone.utc
    )


# --------------------------------------------------
# 4. Language Detection Tests
# --------------------------------------------------

def test_detect_language_english():
    text = (
        "Artificial intelligence is transforming "
        "scientific research and modern technology."
    )

    assert detect_language(text) == "en"


def test_detect_language_persian():
    text = (
        "هوش مصنوعی در سال‌های اخیر پیشرفت بسیار زیادی "
        "داشته است و کاربردهای فراوانی دارد."
    )

    assert detect_language(text) == "fa"


def test_detect_language_short_text():
    assert detect_language("Hello") == ""


def test_detect_language_invalid_input():
    with pytest.raises(TypeError):
        detect_language(123)


def test_detect_language_invalid_min_chars():
    with pytest.raises(ValueError):
        detect_language("Some text", min_chars=0)


def test_add_language_detection():
    record = {
        "content": (
            "Artificial intelligence is transforming "
            "scientific research and modern technology."
        ),
        "language": "",
    }

    result = add_language_detection(record)

    assert result["language"] == "en"


def test_add_language_detection_preserves_language():
    record = {"language": "DE"}

    result = add_language_detection(record)

    assert result["language"] == "de"


# --------------------------------------------------
# 5. URL Normalization Tests
# --------------------------------------------------

def test_normalize_url_removes_tracking_parameters():
    url = "https://example.com/page?utm_source=test"

    assert normalize_url(url) == "https://example.com/page"


def test_normalize_url_removes_trailing_slash():
    assert normalize_url(
        "https://example.com/page/"
    ) == normalize_url(
        "https://example.com/page"
    )


def test_normalize_url_preserves_meaningful_parameters():
    first = "https://example.com/page?id=1"
    second = "https://example.com/page?id=2"

    assert normalize_url(first) != normalize_url(second)


# --------------------------------------------------
# 6. Deduplication Tests
# --------------------------------------------------

def test_remove_duplicate_records():
    records = [
        {
            "record_id": "1",
            "title": "Machine Learning",
            "url": "https://example.com/ml?utm_source=test",
            "source": "web",
            "metadata": {},
        },
        {
            "record_id": "2",
            "title": "Machine Learning",
            "url": "https://example.com/ml/",
            "source": "web",
            "author": "Research Team",
            "content": "Detailed machine learning content.",
            "metadata": {"source_id": "ML-001"},
        },
    ]

    result = remove_duplicate_records(records)

    assert len(result) == 1
    assert result[0]["record_id"] == "2"


def test_remove_duplicate_records_different_sources():
    records = [
        {
            "record_id": "1",
            "source": "github",
            "metadata": {"source_id": "123"},
        },
        {
            "record_id": "2",
            "source": "arxiv",
            "metadata": {"source_id": "123"},
        },
    ]

    result = remove_duplicate_records(records)

    assert len(result) == 2


def test_remove_duplicate_records_invalid_input():
    with pytest.raises(TypeError):
        remove_duplicate_records("invalid")


# --------------------------------------------------
# 7. End-to-End Pipeline Tests
# --------------------------------------------------

def test_preprocess_record():
    raw_data = {
        "title": "Machine Learning with Python",
        "url": "https://github.com/example/ml-project",
        "source": "github",
        "snippet": "A Python machine learning repository.",
        "relevance_score": "0.95",
    }

    result = preprocess_record(raw_data)

    assert set(result.keys()) == set(STANDARD_FIELDS)
    assert result["source"] == "github"
    assert result["content_type"] == "repository"
    assert result["domain"] == "github.com"
    assert result["relevance_score"] == 0.95
    assert result["language"] == "en"


def test_preprocess_record_invalid_input():
    with pytest.raises(TypeError):
        preprocess_record("invalid")


def test_preprocess_records():
    records = [
        {
            "title": "Machine Learning",
            "url": "https://example.com/ml?utm_source=test",
            "source": "web",
            "snippet": "Machine learning introduction.",
        },
        {
            "title": "Machine Learning",
            "url": "https://example.com/ml/",
            "source": "web",
            "content": "Detailed machine learning content.",
        },
        {
            "title": "Deep Learning",
            "url": "https://example.org/deep-learning",
            "source": "arxiv",
        },
    ]

    result = preprocess_records(records)

    assert len(result) == 2


def test_preprocess_records_invalid_input():
    with pytest.raises(TypeError):
        preprocess_records("invalid")
