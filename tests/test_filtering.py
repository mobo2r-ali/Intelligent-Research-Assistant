"""Tests for filtering, sorting, and text search."""

import pytest

from src.filtering import (
    filter_by_category,
    filter_by_content_type,
    filter_by_date,
    filter_by_language,
    filter_by_relevance,
    filter_by_source,
    filter_records,
    search_records,
    sort_records,
)


@pytest.fixture
def sample_records():
    return [
        {
            "record_id": "R-001",
            "title": "Machine Learning in Scientific Research",
            "snippet": "Machine learning supports scientific research.",
            "content": "Machine learning methods analyze scientific data.",
            "source": "arxiv",
            "content_type": "research_paper",
            "published_date": "2025-03-15",
            "language": "en",
            "relevance_score": 0.95,
            "metadata": {"category": "ML"},
        },
        {
            "record_id": "R-002",
            "title": "Natural Language Processing Applications",
            "snippet": "NLP enables computers to understand language.",
            "content": "Natural language processing applications.",
            "source": "crossref",
            "content_type": "research_paper",
            "published_date": "2024-08-20",
            "language": "en",
            "relevance_score": 0.88,
            "metadata": {"category": "NLP"},
        },
        {
            "record_id": "R-003",
            "title": "تحلیل داده با یادگیری ماشین",
            "snippet": "یادگیری ماشین برای تحلیل داده مفید است.",
            "content": "روش های یادگیری ماشین در پژوهش علمی.",
            "source": "wikipedia",
            "content_type": "article",
            "published_date": "2024-02-12",
            "language": "fa",
            "relevance_score": 0.93,
            "metadata": {"category": "ML"},
        },
        {
            "record_id": "R-004",
            "title": "Research Data Management",
            "snippet": None,
            "content": "Research data management improves reproducibility.",
            "source": "web",
            "content_type": "webpage",
            "published_date": None,
            "language": "en",
            "relevance_score": None,
            "metadata": {},
        },
    ]


# Date filtering

def test_filter_by_date_range(sample_records):
    results = filter_by_date(
        sample_records,
        start_date="2024-01-01",
        end_date="2024-12-31",
    )

    assert [r["record_id"] for r in results] == ["R-002", "R-003"]


def test_filter_by_start_date(sample_records):
    results = filter_by_date(
        sample_records,
        start_date="2025-01-01",
    )

    assert [r["record_id"] for r in results] == ["R-001"]


def test_filter_by_end_date(sample_records):
    results = filter_by_date(
        sample_records,
        end_date="2024-12-31",
    )

    assert [r["record_id"] for r in results] == ["R-002", "R-003"]


def test_filter_by_date_without_limits(sample_records):
    results = filter_by_date(sample_records)

    assert results == sample_records
    assert results is not sample_records


def test_filter_by_date_invalid_start():
    with pytest.raises(ValueError, match="Invalid start date"):
        filter_by_date([{"published_date": "2025-01-01"}], start_date="invalid")


def test_filter_by_date_invalid_range():
    with pytest.raises(ValueError, match="Start date cannot be after end date"):
        filter_by_date(
            [],
            start_date="2025-12-31",
            end_date="2025-01-01",
        )


# Source filtering

def test_filter_by_source(sample_records):
    results = filter_by_source(sample_records, "arxiv")

    assert [r["record_id"] for r in results] == ["R-001"]


def test_filter_by_multiple_sources(sample_records):
    results = filter_by_source(
        sample_records,
        ["arxiv", "crossref"],
    )

    assert len(results) == 2


def test_filter_by_source_case_insensitive(sample_records):
    results = filter_by_source(sample_records, "ARXIV")

    assert len(results) == 1


def test_filter_by_source_empty_values(sample_records):
    assert filter_by_source(sample_records, []) == sample_records


# Language filtering

def test_filter_by_language(sample_records):
    results = filter_by_language(sample_records, "fa")

    assert [r["record_id"] for r in results] == ["R-003"]


def test_filter_by_multiple_languages(sample_records):
    results = filter_by_language(sample_records, ["en", "fa"])

    assert len(results) == 4


def test_filter_by_language_case_insensitive(sample_records):
    results = filter_by_language(sample_records, "EN")

    assert len(results) == 3


# Content type and category filtering

def test_filter_by_content_type(sample_records):
    results = filter_by_content_type(sample_records, "research_paper")

    assert len(results) == 2


def test_filter_by_content_type_case_insensitive(sample_records):
    results = filter_by_content_type(sample_records, "RESEARCH_PAPER")

    assert len(results) == 2


def test_filter_by_category(sample_records):
    results = filter_by_category(sample_records, "ml")

    assert [r["record_id"] for r in results] == ["R-001", "R-003"]


def test_filter_by_multiple_categories(sample_records):
    results = filter_by_category(sample_records, ["ML", "NLP"])

    assert len(results) == 3


def test_filter_by_category_without_metadata():
    records = [{"record_id": "R-001", "metadata": None}]

    assert filter_by_category(records, "ML") == []


# Relevance filtering

def test_filter_by_relevance(sample_records):
    results = filter_by_relevance(sample_records, 0.90)

    assert [r["record_id"] for r in results] == ["R-001", "R-003"]


def test_filter_by_relevance_zero(sample_records):
    results = filter_by_relevance(sample_records, 0)

    assert len(results) == 3


def test_filter_by_relevance_without_threshold(sample_records):
    results = filter_by_relevance(sample_records)

    assert len(results) == 4


@pytest.mark.parametrize("threshold", [-0.1, 1.1, float("nan"), float("inf")])
def test_filter_by_relevance_invalid_threshold(threshold):
    with pytest.raises(ValueError):
        filter_by_relevance([], threshold)


def test_filter_by_relevance_string_threshold():
    with pytest.raises(TypeError):
        filter_by_relevance([], "0.8")


def test_filter_by_relevance_boolean_threshold():
    with pytest.raises(TypeError):
        filter_by_relevance([], True)


# Combined filtering

def test_filter_records_combined(sample_records):
    results = filter_records(
        sample_records,
        sources=["arxiv", "crossref"],
        languages=["en"],
        content_types=["research_paper"],
        min_score=0.90,
    )

    assert [r["record_id"] for r in results] == ["R-001"]


def test_filter_records_without_filters(sample_records):
    results = filter_records(sample_records)

    assert len(results) == len(sample_records)
    assert all(a is b for a, b in zip(sample_records, results))


# Sorting

def test_sort_by_relevance_descending(sample_records):
    results = sort_records(sample_records, sort_by="relevance")

    assert [r["record_id"] for r in results] == [
        "R-001", "R-003", "R-002", "R-004"
    ]


def test_sort_by_relevance_ascending(sample_records):
    results = sort_records(
        sample_records,
        sort_by="relevance",
        descending=False,
    )

    assert [r["record_id"] for r in results] == [
        "R-002", "R-003", "R-001", "R-004"
    ]


def test_sort_by_date(sample_records):
    results = sort_records(sample_records, sort_by="date")

    assert [r["record_id"] for r in results] == [
        "R-001", "R-002", "R-003", "R-004"
    ]


def test_sort_invalid_option(sample_records):
    with pytest.raises(ValueError):
        sort_records(sample_records, sort_by="invalid")


def test_sort_invalid_direction(sample_records):
    with pytest.raises(TypeError):
        sort_records(sample_records, descending="yes")


# Text search

def test_search_records_default_fields(sample_records):
    results = search_records(sample_records, "machine learning")

    assert [r["record_id"] for r in results] == ["R-001"]


def test_search_records_case_insensitive(sample_records):
    results = search_records(sample_records, "MACHINE LEARNING")

    assert [r["record_id"] for r in results] == ["R-001"]


def test_search_records_persian(sample_records):
    results = search_records(sample_records, "یادگیری ماشین")

    assert [r["record_id"] for r in results] == ["R-003"]


def test_search_records_selected_fields(sample_records):
    results = search_records(
        sample_records,
        "research",
        fields=["title"],
    )

    assert [r["record_id"] for r in results] == ["R-001", "R-004"]


def test_search_records_empty_query(sample_records):
    assert search_records(sample_records, "") == []
    assert search_records(sample_records, "   ") == []


def test_search_records_empty_fields(sample_records):
    assert search_records(
        sample_records,
        "machine",
        fields=[],
    ) == []


def test_search_records_invalid_query(sample_records):
    with pytest.raises(TypeError):
        search_records(sample_records, 123)


def test_search_records_invalid_fields(sample_records):
    with pytest.raises(TypeError):
        search_records(sample_records, "machine", fields=123)


def test_search_records_invalid_field_item(sample_records):
    with pytest.raises(TypeError):
        search_records(sample_records, "machine", fields=["title", 123])


# Input validation

@pytest.mark.parametrize(
    "function",
    [
        filter_by_date,
        filter_by_source,
        filter_by_language,
        filter_by_content_type,
        filter_by_category,
        filter_by_relevance,
        filter_records,
        sort_records,
        search_records,
    ],
)
def test_functions_reject_non_list_records(function):
    with pytest.raises(TypeError, match="Records must be a list"):
        if function is search_records:
            function("invalid", "query")
        else:
            function("invalid")


@pytest.mark.parametrize(
    "function",
    [
        filter_by_date,
        filter_by_source,
        filter_by_language,
        filter_by_content_type,
        filter_by_category,
        filter_by_relevance,
        filter_records,
        sort_records,
        search_records,
    ],
)
def test_functions_reject_non_dictionary_records(function):
    with pytest.raises(TypeError, match="Each record must be a dictionary"):
        if function is search_records:
            function([{"record_id": "R-001"}, "invalid"], "query")
        else:
            function([{"record_id": "R-001"}, "invalid"])
