"""Database schema initialization."""

import sqlite3


def initialize_database(connection: sqlite3.Connection) -> None:
    """Create database tables and indexes if they do not exist."""

    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS research_records (
            record_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            url TEXT,
            domain TEXT,
            source TEXT,
            content_type TEXT,
            snippet TEXT,
            content TEXT,
            author TEXT,
            published_date TEXT,
            retrieved_at TEXT,
            language TEXT,

            relevance_score REAL
                CHECK (
                    relevance_score IS NULL
                    OR (
                        relevance_score >= 0
                        AND relevance_score <= 1
                    )
                ),

            metadata TEXT NOT NULL DEFAULT '{}'
                CHECK (json_valid(metadata))
        );

        CREATE INDEX IF NOT EXISTS idx_records_source
        ON research_records(source);

        CREATE INDEX IF NOT EXISTS idx_records_language
        ON research_records(language);

        CREATE INDEX IF NOT EXISTS idx_records_content_type
        ON research_records(content_type);

        CREATE INDEX IF NOT EXISTS idx_records_published_date
        ON research_records(published_date);

        CREATE INDEX IF NOT EXISTS idx_records_relevance
        ON research_records(relevance_score);


        CREATE TABLE IF NOT EXISTS search_history (
            search_id INTEGER PRIMARY KEY AUTOINCREMENT,

            query TEXT NOT NULL
                CHECK (length(trim(query)) > 0),

            searched_at TEXT NOT NULL,

            results_count INTEGER NOT NULL DEFAULT 0
                CHECK (results_count >= 0),

            filters TEXT NOT NULL DEFAULT '{}'
                CHECK (json_valid(filters))
        );

        CREATE INDEX IF NOT EXISTS idx_history_searched_at
        ON search_history(searched_at);
        """
    )

    connection.commit()
