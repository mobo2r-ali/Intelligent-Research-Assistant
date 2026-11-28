"""Tests for the SQLite database package."""

import sqlite3

import pytest

from src.database import (
    add_search_history,
    delete_record,
    delete_search_history,
    get_connection,
    get_record,
    get_records,
    get_search_history,
    initialize_database,
    insert_record,
    query_records,
    search_history,
    update_record,
)


@pytest.fixture
def db(tmp_path):
    """Create a temporary initialized database."""
    db_path = tmp_path / "test_database.db"

    connection = get_connection(db_path)
    initialize_database(connection)

    yield connection

    connection.close()


@pytest.fixture
def sample_records():
    """Return sample research records."""
    return [
        {
            "record_id": "DB-001",
            "title": "Machine Learning Research",
            "url": "https://example.com/ml",
            "domain": "example.com",
            "source": "arxiv",
            "content_type": "research_paper",
            "snippet": "Applications of machine learning",
            "content": "Machine learning in scientific research",
            "author": "Author One",
            "published_date": "2025-03-15",
            "retrieved_at": "2026-11-28T10:00:00+00:00",
            "language": "en",
            "relevance_score": 0.95,
            "metadata": {
                "category": "ML",
                "tags": ["AI", "research"],
            },
        },
        {
            "record_id": "DB-002",
            "title": "کاربرد یادگیری ماشین در پژوهش علمی",
            "url": "https://example.com/fa",
            "domain": "example.com",
            "source": "wikipedia",
            "content_type": "article",
            "snippet": "یادگیری ماشین و پژوهش علمی",
            "content": "این متن درباره یادگیری ماشین است.",
            "author": "نویسنده",
            "published_date": "2024-02-12",
            "retrieved_at": "2026-11-28T10:00:00+00:00",
            "language": "fa",
            "relevance_score": 0.93,
            "metadata": {
                "category": "ML",
                "tags": ["هوش مصنوعی"],
            },
        },
        {
            "record_id": "DB-003",
            "title": "Research Data Management",
            "url": "https://example.com/data",
            "domain": "example.com",
            "source": "crossref",
            "content_type": "research_paper",
            "snippet": "Scientific data management",
            "content": "Managing scientific research data",
            "author": "Author Three",
            "published_date": "2025-01-25",
            "retrieved_at": "2026-11-28T10:00:00+00:00",
            "language": "en",
            "relevance_score": 0.82,
            "metadata": {
                "category": "DS",
            },
        },
    ]


@pytest.fixture
def populated_db(db, sample_records):
    """Return a database populated with sample records."""
    for record in sample_records:
        assert insert_record(db, record) is True

    return db


# Connection and schema


def test_connection_configuration(db):
    assert isinstance(db, sqlite3.Connection)
    assert db.row_factory is sqlite3.Row

    foreign_keys = db.execute(
        "PRAGMA foreign_keys"
    ).fetchone()[0]

    assert foreign_keys == 1


def test_schema_tables_exist(db):
    rows = db.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        """
    ).fetchall()

    names = {row["name"] for row in rows}

    assert "research_records" in names
    assert "search_history" in names


def test_schema_initialization_is_idempotent(db):
    initialize_database(db)

    tables = db.execute(
        """
        SELECT COUNT(*)
        FROM sqlite_master
        WHERE type = 'table'
        AND name IN ('research_records', 'search_history')
        """
    ).fetchone()[0]

    assert tables == 2


# Record operations


def test_insert_and_get_record(db, sample_records):
    record = sample_records[0]

    assert insert_record(db, record) is True

    result = get_record(db, "DB-001")

    assert result is not None
    assert result["title"] == record["title"]
    assert result["metadata"]["category"] == "ML"


def test_duplicate_record_is_ignored(db, sample_records):
    record = sample_records[0]

    assert insert_record(db, record) is True
    assert insert_record(db, record) is False

    assert len(get_records(db)) == 1


def test_persian_metadata_is_preserved(db, sample_records):
    insert_record(db, sample_records[1])

    result = get_record(db, "DB-002")

    assert result["title"] == sample_records[1]["title"]
    assert result["metadata"]["tags"] == ["هوش مصنوعی"]


def test_get_records(populated_db):
    records = get_records(populated_db)

    assert len(records) == 3
    assert [r["record_id"] for r in records] == [
        "DB-001",
        "DB-002",
        "DB-003",
    ]


def test_get_records_with_limit(populated_db):
    records = get_records(populated_db, limit=2)

    assert len(records) == 2


def test_get_missing_record(db):
    assert get_record(db, "UNKNOWN") is None


def test_update_record(populated_db):
    updated = update_record(
        populated_db,
        "DB-001",
        {
            "title": "Updated Machine Learning Research",
            "relevance_score": 0.98,
            "metadata": {
                "category": "ML",
                "tags": ["AI", "updated"],
            },
        },
    )

    assert updated is True

    record = get_record(populated_db, "DB-001")

    assert record["title"] == "Updated Machine Learning Research"
    assert record["relevance_score"] == 0.98
    assert record["metadata"]["tags"] == ["AI", "updated"]


def test_update_missing_record(populated_db):
    assert update_record(
        populated_db,
        "UNKNOWN",
        {"title": "New title"},
    ) is False


def test_update_rejects_record_id(populated_db):
    with pytest.raises(ValueError):
        update_record(
            populated_db,
            "DB-001",
            {"record_id": "DB-999"},
        )


def test_update_rejects_empty_updates(populated_db):
    with pytest.raises(ValueError):
        update_record(populated_db, "DB-001", {})


def test_delete_record(populated_db):
    assert delete_record(populated_db, "DB-003") == 1
    assert get_record(populated_db, "DB-003") is None


def test_delete_missing_record(populated_db):
    assert delete_record(populated_db, "UNKNOWN") == 0


def test_insert_rejects_invalid_record(db):
    with pytest.raises(ValueError):
        insert_record(
            db,
            {
                "record_id": "",
                "title": "Invalid",
            },
        )


def test_insert_rejects_invalid_metadata(db):
    with pytest.raises(TypeError):
        insert_record(
            db,
            {
                "record_id": "INVALID",
                "title": "Invalid metadata",
                "metadata": "not a dictionary",
            },
        )


def test_insert_rejects_invalid_score(db):
    with pytest.raises(ValueError):
        insert_record(
            db,
            {
                "record_id": "INVALID",
                "title": "Invalid score",
                "relevance_score": 1.5,
            },
        )


# Search history


def test_add_and_get_search_history(db):
    search_id = add_search_history(
        db,
        "machine learning",
        results_count=5,
        filters={"language": "en"},
    )

    history = get_search_history(db)

    assert len(history) == 1
    assert history[0]["search_id"] == search_id
    assert history[0]["query"] == "machine learning"
    assert history[0]["filters"]["language"] == "en"


def test_search_history_by_query(db):
    add_search_history(db, "machine learning")
    add_search_history(db, "deep learning")

    results = search_history(db, "machine")

    assert len(results) == 1
    assert results[0]["query"] == "machine learning"


def test_persian_search_history(db):
    add_search_history(db, "یادگیری ماشین")

    results = search_history(db, "یادگیری")

    assert len(results) == 1


def test_delete_search_history(db):
    search_id = add_search_history(db, "test query")
    assert delete_search_history(db, search_id) == 1
    assert get_search_history(db) == []


def test_search_history_validation(db):
    with pytest.raises(ValueError):
        add_search_history(db, "")

    with pytest.raises(ValueError):
        add_search_history(db, "query", results_count=-1)

    with pytest.raises(TypeError):
        add_search_history(db, "query", results_count=True)

    with pytest.raises(TypeError):
        add_search_history(db, "query", filters=[])


# SQL search and filtering


def test_text_search(populated_db):
    results = query_records(
        populated_db,
        query="Machine Learning",
    )

    assert len(results) == 1
    assert results[0]["record_id"] == "DB-001"


def test_source_language_and_score_filters(populated_db):
    results = query_records(
        populated_db,
        source="arxiv",
        language="en",
        min_score=0.90,
    )

    assert len(results) == 1
    assert results[0]["record_id"] == "DB-001"


def test_persian_language_and_date_filters(populated_db):
    results = query_records(
        populated_db,
        language="fa",
        start_date="2024-01-01",
        end_date="2024-12-31",
    )

    assert len(results) == 1
    assert results[0]["record_id"] == "DB-002"


def test_content_type_filter(populated_db):
    results = query_records(
        populated_db,
        content_type="research_paper",
    )

    assert len(results) == 2


def test_category_filter(populated_db):
    results = query_records(
        populated_db,
        category="ML",
    )

    assert len(results) == 2


def test_combined_filters(populated_db):
    results = query_records(
        populated_db,
        language="en",
        content_type="research_paper",
        category="ML",
        min_score=0.90,
    )

    assert len(results) == 1
    assert results[0]["record_id"] == "DB-001"


def test_sorting_and_limit(populated_db):
    results = query_records(
        populated_db,
        sort_by="date",
        descending=False,
        limit=1,
    )

    assert len(results) == 1
    assert results[0]["record_id"] == "DB-002"


def test_missing_values_are_sorted_last(db, sample_records):
    sample_records[2]["published_date"] = None

    for record in sample_records:
        insert_record(db, record)

    results = query_records(
        db,
        sort_by="date",
        descending=False,
    )

    assert results[-1]["record_id"] == "DB-003"


def test_sql_injection_is_safe(populated_db):
    results = query_records(
        populated_db,
        source="' OR 1=1 --",
    )

    assert results == []


def test_empty_query_returns_empty_list(populated_db):
    assert query_records(populated_db, query="   ") == []


def test_query_validation(populated_db):
    with pytest.raises(TypeError):
        query_records(populated_db, source=["arxiv"])

    with pytest.raises(ValueError):
        query_records(populated_db, min_score=float("nan"))

    with pytest.raises(ValueError):
        query_records(populated_db, min_score=float("inf"))

    with pytest.raises(TypeError):
        query_records(populated_db, min_score=True)

    with pytest.raises(ValueError):
        query_records(populated_db, sort_by="title")

    with pytest.raises(ValueError):
        query_records(populated_db, limit=0)

    with pytest.raises(TypeError):
        query_records(populated_db, limit=True)

    with pytest.raises(ValueError):
        query_records(
            populated_db,
            start_date="2025-01-01",
            end_date="2024-01-01",
        )


# Transaction and integrity


def test_transaction_rollback(db):
    before = len(get_records(db))

    with pytest.raises(RuntimeError), db:
        db.execute(
            """
                INSERT INTO research_records (
                    record_id,
                    title,
                    metadata
                )
                VALUES (?, ?, ?)
                """,
            ("ROLLBACK-001", "Temporary record", "{}"),
        )

        raise RuntimeError("Simulated failure")

    after = len(get_records(db))

    assert before == after
    assert get_record(db, "ROLLBACK-001") is None


def test_database_constraints(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO research_records (
                record_id,
                title,
                relevance_score,
                metadata
            )
            VALUES (?, ?, ?, ?)
            """,
            ("INVALID-001", "Invalid score", 1.5, "{}"),
        )

    db.rollback()

    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO research_records (
                record_id,
                title,
                metadata
            )
            VALUES (?, ?, ?)
            """,
            ("INVALID-002", "Invalid JSON", "{invalid json"),
        )

    db.rollback()


def test_database_integrity(db):
    result = db.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    assert result == "ok"

    foreign_key_issues = db.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    assert foreign_key_issues == []
