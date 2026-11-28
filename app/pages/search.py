"""Research search page."""

from typing import Any

import streamlit as st

from app.config import DATABASE_PATH
from app.search import build_hybrid_search_results
from app.components.result_card import (
    prepare_search_result_card,
    render_result_card,
)

from src.database import (
    get_connection,
    add_search_history,
)


def record_search_history(
    query: str,
    results_count: int,
    filters: dict | None = None,
) -> int:
    """Store a successful search in the database."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")

    if (
        not isinstance(results_count, int)
        or isinstance(results_count, bool)
        or results_count < 0
    ):
        raise ValueError(
            "results_count must be a non-negative integer"
        )

    if filters is not None and not isinstance(filters, dict):
        raise TypeError("filters must be a dictionary or None")

    connection = None

    try:
        connection = get_connection(DATABASE_PATH)

        return add_search_history(
            connection,
            query=query.strip(),
            results_count=results_count,
            filters=filters,
        )

    finally:
        if connection is not None:
            connection.close()


def prepare_search_page_data(
    query: str,
    max_results: int = 5,
) -> dict[str, Any]:
    """Prepare hybrid search results for the Streamlit UI."""

    if not isinstance(query, str) or not query.strip():
        return {
            "success": False,
            "error": "Please enter a research topic.",
            "query": "",
            "total_results": 0,
            "results": [],
            "source_errors": {},
        }

    if (
        not isinstance(max_results, int)
        or isinstance(max_results, bool)
        or not 1 <= max_results <= 20
    ):
        return {
            "success": False,
            "error": "Number of results must be between 1 and 20.",
            "query": query.strip(),
            "total_results": 0,
            "results": [],
            "source_errors": {},
        }

    try:
        response = build_hybrid_search_results(
            query=query.strip(),
            max_results=max_results,
        )

        prepared_results = [
            prepare_search_result_card(item)
            | {
                "library_record": item,
                "record_id": item["id"],
                "lexical_score": item["lexical_score"],
                "semantic_score": item["semantic_score"],
                "combined_score": item["combined_score"],
            }
            for item in response["results"]
        ]

        return {
            "success": True,
            "error": None,
            "query": response["query"],
            "total_results": response["total_results"],
            "results": prepared_results,
            "source_errors": response["source_errors"],
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error),
            "query": query.strip(),
            "total_results": 0,
            "results": [],
            "source_errors": {},
        }


def build_search_ui_state(
    search_data: dict[str, Any],
) -> dict[str, Any]:
    """Prepare a consistent UI state from search page data."""

    if not search_data["success"]:
        return {
            "status": "error",
            "message": search_data["error"],
            "results": [],
            "source_errors": {},
        }

    results = search_data["results"]
    source_errors = search_data["source_errors"]

    if not results:
        status = "empty"
        message = "No research results were found."
    else:
        status = "success"
        message = f"{len(results)} research results found."

    return {
        "status": status,
        "message": message,
        "results": results,
        "source_errors": source_errors,
    }


def render_search_page() -> None:
    """Render the research search page."""

    st.title("Research Search")
    st.write(
        "Search scientific and research resources "
        "across multiple sources using hybrid search."
    )

    with st.form("research_search_form"):
        query = st.text_input(
            "Research topic",
            placeholder="e.g. Machine learning in healthcare",
        )

        max_results = st.slider(
            "Maximum results per source",
            min_value=1,
            max_value=20,
            value=5,
        )

        submitted = st.form_submit_button(
            "Search",
            type="primary",
        )

    if submitted:
        if not query.strip():
            st.warning("Please enter a research topic.")
            return

        with st.spinner("Searching research sources..."):
            search_data = prepare_search_page_data(
                query=query,
                max_results=max_results,
            )

        # Keep the latest search results across Streamlit reruns.
        st.session_state["last_search_data"] = search_data

        ui_state = build_search_ui_state(search_data)

        # Record history only after a new successful non-empty search.
        if ui_state["status"] == "success":
            try:
                history_id = record_search_history(
                    query=search_data["query"],
                    results_count=search_data["total_results"],
                    filters={"max_results": max_results},
                )
                st.caption(
                    f"Search saved to history (ID: {history_id})."
                )

            except Exception as error:
                st.warning(
                    "Search completed, but history could not be saved: "
                    f"{error}"
                )

    else:
        search_data = st.session_state.get("last_search_data")

        if search_data is None:
            st.info("Enter a research topic and click Search.")
            return

        ui_state = build_search_ui_state(search_data)

    if ui_state["status"] == "error":
        st.error(ui_state["message"])
        return

    if ui_state["status"] == "empty":
        st.info(ui_state["message"])
        return

    st.success(ui_state["message"])

    if ui_state["source_errors"]:
        with st.expander("Source warnings", expanded=True):
            for source, error in ui_state["source_errors"].items():
                st.warning(f"{source}: {error}")

    st.subheader("Search Results")

    for result in ui_state["results"]:
        render_result_card(result["library_record"])
