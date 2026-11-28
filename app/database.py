"""Database utilities for the Streamlit application."""

from app.config import DATABASE_PATH
from src.database import (
    get_connection,
    initialize_database,
    get_records,
    get_search_history,
)


def get_database_stats() -> dict:
    """Return database statistics using a safely managed connection."""
    connection = None

    try:
        connection = get_connection(DATABASE_PATH)
        initialize_database(connection)

        records = get_records(connection)
        history = get_search_history(connection)

        return {
            "database_connected": True,
            "records_count": len(records),
            "history_count": len(history),
            "database_path": str(DATABASE_PATH),
        }

    except Exception as error:
        return {
            "database_connected": False,
            "error": str(error),
        }

    finally:
        if connection is not None:
            connection.close()
