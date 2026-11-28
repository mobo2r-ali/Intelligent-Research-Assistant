# SQLite Database Module

The database module provides persistent storage for research records and search history.

It uses Python's built-in `sqlite3` library and does not require an external database server.

## Features

- SQLite connection management
- Automatic schema and index initialization
- Research record CRUD operations
- Duplicate record handling
- JSON metadata storage
- Persian and multilingual text preservation
- Search history management
- SQL-level text search
- Advanced filtering and sorting
- Transaction rollback support
- Database integrity checks

## Project Structure

```text
src/database/
    __init__.py
    connection.py
    schema.py
    records.py
    history.py
    queries.py
```

## Quick Start

```python
from src.database import (
    get_connection,
    initialize_database,
    insert_record,
    get_record,
    query_records,
)

# Create a database connection
connection = get_connection("data/research_assistant.db")

# Initialize tables and indexes
initialize_database(connection)

# Insert a research record
record = {
    "record_id": "R-001",
    "title": "Machine Learning Research",
    "source": "arxiv",
    "language": "en",
    "relevance_score": 0.95,
    "metadata": {
        "category": "ML",
        "tags": ["AI", "research"],
    },
}

insert_record(connection, record)

# Retrieve a record
result = get_record(connection, "R-001")

# Search records
results = query_records(
    connection,
    query="Machine Learning",
    language="en",
    min_score=0.80,
)

connection.close()
```

## Research Record Operations

Available functions:

- `insert_record(connection, record)`
- `get_record(connection, record_id)`
- `get_records(connection, limit=None)`
- `update_record(connection, record_id, updates)`
- `delete_record(connection, record_id)`

`insert_record` returns `True` when a record is inserted and `False` when its ID already exists.

Existing records are not automatically replaced.

## Search History

Available functions:

- `add_search_history(connection, query, results_count=0, filters=None)`
- `get_search_history(connection, limit=20)`
- `search_history(connection, query)`
- `delete_search_history(connection, search_id)`

Search timestamps are stored in UTC using ISO 8601 format.

## Advanced Search

`query_records` supports:

| Parameter | Description |
|---|---|
| query | Search title, snippet, and content |
| source | Filter by source |
| language | Filter by language |
| content_type | Filter by content type |
| category | Filter by metadata category |
| start_date | Publication date lower bound |
| end_date | Publication date upper bound |
| min_score | Minimum relevance score |
| sort_by | `relevance` or `date` |
| descending | Sort direction |
| limit | Maximum number of results |

All user-provided SQL values are parameterized.

## Database Initialization

```python
connection = get_connection("data/research_assistant.db")
initialize_database(connection)
```

For tests, an in-memory database can be used:

```python
connection = get_connection(":memory:")
initialize_database(connection)
```

## Testing

Run database tests:

```bash
pytest tests/test_database.py -v
```

Run the complete project test suite:

```bash
pytest -v
```

Run database coverage:

```bash
pytest tests/test_database.py \
    --cov=src.database \
    --cov-report=term-missing
```

## Notes

- SQLite is suitable for the current single-user application.
- The database file should not be committed to Git.
- Connections should be closed when no longer needed.
- Database operations use transactions where appropriate.
- JSON metadata is stored as UTF-8-compatible JSON text.