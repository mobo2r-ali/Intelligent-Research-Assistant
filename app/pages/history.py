"""Search history page."""

import streamlit as st

from app.config import DATABASE_PATH
from src.database import (
    get_connection,
    get_search_history,
    delete_search_history,
)


def prepare_history_data(
    records: list[dict],
    query: str = "",
) -> dict:
    """Prepare search history records for the UI."""

    if not isinstance(records, list):
        raise TypeError("records must be a list")

    if not isinstance(query, str):
        raise TypeError("query must be a string")

    for record in records:
        if not isinstance(record, dict):
            raise TypeError(
                "Each history record must be a dictionary"
            )

    normalized_query = query.strip().casefold()

    if normalized_query:
        filtered_records = [
            record
            for record in records
            if normalized_query in str(
                record.get("query", "")
            ).casefold()
        ]
    else:
        filtered_records = records.copy()

    return {
        "total_count": len(records),
        "filtered_count": len(filtered_records),
        "records": filtered_records,
        "query": query,
        "is_empty": len(records) == 0,
        "no_matches": (
            len(records) > 0
            and len(filtered_records) == 0
        ),
    }


def load_history_records(limit: int = 100) -> dict:
    """Load recent search history from the database."""

    connection = None

    try:
        connection = get_connection(DATABASE_PATH)

        records = get_search_history(
            connection,
            limit=limit,
        )

        return {
            "success": True,
            "records": records,
            "total_count": len(records),
            "error": None,
        }

    except Exception as exc:
        return {
            "success": False,
            "records": [],
            "total_count": 0,
            "error": str(exc),
        }

    finally:
        if connection is not None:
            connection.close()


def delete_history_record(search_id: int) -> dict:
    """Delete one search history record."""

    connection = None

    try:
        connection = get_connection(DATABASE_PATH)

        deleted_count = delete_search_history(
            connection,
            search_id,
        )

        return {
            "success": True,
            "deleted_count": deleted_count,
            "error": None,
        }

    except Exception as exc:
        return {
            "success": False,
            "deleted_count": 0,
            "error": str(exc),
        }

    finally:
        if connection is not None:
            connection.close()


def render_history_page() -> None:
    """Render the search history page."""

    st.title("🕘 Search History")
    st.caption("Review and manage your previous searches.")

    database_result = load_history_records()

    if not database_result["success"]:
        st.error(
            f"Could not load search history: "
            f"{database_result['error']}"
        )
        return

    records = database_result["records"]

    st.metric(
        "Total Searches",
        database_result["total_count"],
    )

    query = st.text_input(
        "Search History",
        placeholder="Search previous queries...",
    )

    page_data = prepare_history_data(
        records,
        query=query,
    )

    if page_data["is_empty"]:
        st.info(
            "No search history available yet. "
            "Your searches will appear here."
        )
        return

    if page_data["no_matches"]:
        st.warning("No matching search history found.")
        return

    st.caption(
        f"Showing {page_data['filtered_count']} "
        f"of {page_data['total_count']} searches."
    )

    for record in page_data["records"]:
        search_id = record["search_id"]

        with st.container(border=True):
            st.subheader(record.get("query", "Untitled search"))

            col1, col2 = st.columns(2)

            with col1:
                st.caption(
                    f"Date: {record.get('searched_at', 'Unknown')}"
                )

            with col2:
                st.caption(
                    f"Results: {record.get('results_count', 0)}"
                )

            filters = record.get("filters")

            if filters:
                with st.expander("Search Filters"):
                    st.json(filters)

            confirm_key = f"confirm_delete_history_{search_id}"

            confirmed = st.checkbox(
                "Confirm deletion",
                key=confirm_key,
            )

            if st.button(
                "Delete Search",
                key=f"delete_history_{search_id}",
                disabled=not confirmed,
            ):
                result = delete_history_record(search_id)

                if result["success"] and result["deleted_count"] > 0:
                    st.success("Search history entry deleted.")
                    st.rerun()

                elif result["success"]:
                    st.warning("No history entry was deleted.")

                else:
                    st.error(
                        f"Deletion failed: {result['error']}"
                    )
