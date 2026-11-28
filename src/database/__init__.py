"""Database package for Intelligent Research Assistant."""

from src.database.connection import get_connection
from src.database.history import (
    add_search_history,
    delete_search_history,
    get_search_history,
    search_history,
)
from src.database.queries import normalize_date, query_records
from src.database.records import (
    delete_record,
    get_record,
    get_records,
    insert_record,
    update_record,
)
from src.database.schema import initialize_database

__all__ = [
    "add_search_history",
    "delete_record",
    "delete_search_history",
    "get_connection",
    "get_record",
    "get_records",
    "get_search_history",
    "initialize_database",
    "insert_record",
    "normalize_date",
    "query_records",
    "search_history",
    "update_record",
]
