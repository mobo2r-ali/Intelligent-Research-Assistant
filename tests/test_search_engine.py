import pytest

from src.search import search_engine


def make_result(title, url, snippet="", source="test"):
    return {
        "title": title,
        "url": url,
        "snippet": snippet,
        "source": source,
        "metadata": {}
    }


@pytest.mark.parametrize(
    "query",
    ["", "   ", None, 123, "A"]
)
def test_invalid_query(query):
    result = search_engine.search_all(query)

    assert result["total_results"] == 0
    assert result["all_results"] == []
    assert result["validation_error"] is not None


def test_query_validation_and_normalization(monkeypatch):
    def fake_search(query, max_results):
        assert query == "Python Machine Learning"
        return [
            make_result(
                "Python Machine Learning",
                "https://example.com/python",
                "Python machine learning tutorial"
            )
        ]

    monkeypatch.setattr(
        search_engine,
        "SEARCH_SOURCES",
        {"test": fake_search}
    )

    result = search_engine.search_all(
        "  Python   Machine Learning  "
    )

    assert result["query"] == "Python Machine Learning"
    assert result["total_results"] == 1
    assert result["validation_error"] is None


def test_result_processing_and_ranking(monkeypatch):
    def fake_search(query, max_results):
        return [
            make_result(
                "Python Machine Learning",
                "https://example.com/python",
                "Python machine learning project"
            ),
            make_result(
                "History of Computer Science",
                "https://example.com/history",
                "Historical research"
            )
        ]

    monkeypatch.setattr(
        search_engine,
        "SEARCH_SOURCES",
        {"test": fake_search}
    )

    result = search_engine.search_all("Python Machine Learning")

    assert result["total_results"] == 2

    ranked = result["all_results"]

    assert ranked[0]["relevance_score"] >= ranked[1]["relevance_score"]
    assert ranked[0]["relevance_score"] == 1.0
    assert ranked[1]["relevance_score"] == 0.0

    for item in ranked:
        assert "id" in item
        assert "domain" in item
        assert "retrieved_at" in item
        assert "relevance_score" in item


def test_duplicate_removal_across_sources(monkeypatch):
    def first_source(query, max_results):
        return [
            make_result(
                "Python Machine Learning",
                "https://example.com/python",
                "Python tutorial",
                "first"
            )
        ]

    def second_source(query, max_results):
        return [
            make_result(
                "Python Machine Learning",
                "https://example.com/python/",
                "Duplicate result",
                "second"
            )
        ]

    monkeypatch.setattr(
        search_engine,
        "SEARCH_SOURCES",
        {
            "first": first_source,
            "second": second_source
        }
    )

    result = search_engine.search_all("Python Machine Learning")

    assert len(result["source_results"]["first"]) == 1
    assert len(result["source_results"]["second"]) == 1
    assert result["total_results"] == 1


def test_one_source_failure_does_not_stop_others(monkeypatch):
    def failing_source(query, max_results):
        raise RuntimeError("Simulated API failure")

    def working_source(query, max_results):
        return [
            make_result(
                "Python Machine Learning",
                "https://example.com/python"
            )
        ]

    monkeypatch.setattr(
        search_engine,
        "SEARCH_SOURCES",
        {
            "failing": failing_source,
            "working": working_source
        }
    )

    result = search_engine.search_all("Python Machine Learning")

    assert result["total_results"] == 1
    assert "failing" in result["source_errors"]
    assert "working" not in result["source_errors"]
    assert len(result["source_results"]["working"]) == 1


def test_all_sources_failure(monkeypatch):
    def failing_source(query, max_results):
        raise RuntimeError("Simulated API failure")

    monkeypatch.setattr(
        search_engine,
        "SEARCH_SOURCES",
        {
            "source_one": failing_source,
            "source_two": failing_source,
            "source_three": failing_source
        }
    )

    result = search_engine.search_all("Artificial Intelligence")

    assert result["total_results"] == 0
    assert len(result["source_errors"]) == 3
    assert len(result["source_results"]) == 3
    assert result["all_results"] == []

    assert all(
        results == []
        for results in result["source_results"].values()
    )
from src.search.result_processing import (
    normalize_result,
    calculate_relevance,
    rank_results,
    remove_duplicates
)


def test_normalize_invalid_inputs():
    assert normalize_result(None) is None
    assert normalize_result("invalid") is None


def test_normalize_missing_title():
    assert normalize_result({
        "url": "https://example.com"
    }) is None


def test_normalize_missing_url():
    assert normalize_result({
        "title": "Python Machine Learning"
    }) is None


def test_normalize_invalid_metadata():
    result = normalize_result({
        "title": "Python Machine Learning",
        "url": "https://example.com",
        "metadata": "invalid"
    })

    assert result["metadata"] == {}


def test_calculate_relevance_without_snippet():
    scores = calculate_relevance(
        "Python Machine Learning",
        {
            "title": "Python Machine Learning",
            "snippet": ""
        }
    )

    assert scores["title_score"] == 1.0
    assert scores["snippet_score"] is None
    assert scores["relevance_score"] == 1.0


def test_calculate_relevance_empty_query():
    scores = calculate_relevance(
        "",
        {"title": "Python"}
    )

    assert scores["relevance_score"] == 0.0
    assert scores["snippet_score"] is None


def test_rank_results_with_missing_score():
    ranked = rank_results([
        {"title": "A"},
        {"title": "B", "relevance_score": 0.9},
        {"title": "C", "relevance_score": 0.2}
    ])

    assert ranked[0]["title"] == "B"
    assert ranked[1]["title"] == "C"
    assert ranked[2]["title"] == "A"


def test_remove_duplicates_empty_input():
    assert remove_duplicates([]) == []
def test_invalid_results_are_skipped(monkeypatch):
    def fake_search(query, max_results):
        return [
            {
                "title": "Python Machine Learning",
                "url": "https://example.com/python",
                "snippet": "Python machine learning tutorial",
                "source": "test"
            },
            {
                "url": "https://example.com/missing-title"
            },
            {
                "title": "Missing URL"
            },
            None,
            "invalid result"
        ]

    monkeypatch.setattr(
        search_engine,
        "SEARCH_SOURCES",
        {"test": fake_search}
    )

    result = search_engine.search_all(
        "Python Machine Learning"
    )

    assert result["total_results"] == 1
    assert len(result["source_results"]["test"]) == 1
    assert result["all_results"][0]["title"] == "Python Machine Learning"