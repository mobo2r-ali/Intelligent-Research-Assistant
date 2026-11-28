"""Advanced filtering page for research records."""

from typing import Any

from src.filtering import filter_records, sort_records

from app.config import DATABASE_PATH
from src.database import get_connection, get_records
import streamlit as st

from app.components.result_card import render_result_card


def prepare_filters_page_data(
    records: list[dict],
    sources=None,
    languages=None,
    content_types=None,
    categories=None,
    start_date=None,
    end_date=None,
    min_score=None,
    sort_by="relevance",
    descending=True,
) -> dict[str, Any]:
    """Filter and sort research records for the filters page."""

    filtered = filter_records(
        records,
        sources=sources,
        languages=languages,
        content_types=content_types,
        categories=categories,
        start_date=start_date,
        end_date=end_date,
        min_score=min_score,
    )

    sorted_results = sort_records(
        filtered,
        sort_by=sort_by,
        descending=descending,
    )

    return {
        "total_results": len(sorted_results),
        "results": sorted_results,
        "filters_applied": {
            "sources": sources,
            "languages": languages,
            "content_types": content_types,
            "categories": categories,
            "start_date": start_date,
            "end_date": end_date,
            "min_score": min_score,
            "sort_by": sort_by,
            "descending": descending,
        },
    }


def build_filters_ui_state(
    filters_data: dict | None = None,
    error=None,
) -> dict[str, Any]:
    """Build the UI state for the advanced filters page."""

    if error is not None:
        return {
            "status": "error",
            "message": str(error),
            "results": [],
            "total_results": 0,
        }

    if filters_data is None:
        return {
            "status": "error",
            "message": "No filter data available.",
            "results": [],
            "total_results": 0,
        }

    results = filters_data.get("results", [])
    total_results = filters_data.get("total_results", len(results))

    if not results:
        return {
            "status": "empty",
            "message": "No records match the selected filters.",
            "results": [],
            "total_results": 0,
        }

    return {
        "status": "success",
        "message": f"{total_results} research records found.",
        "results": results,
        "total_results": total_results,
    }


def load_filterable_records() -> dict[str, Any]:
    """Load research records safely from the database."""

    connection = None

    try:
        connection = get_connection(DATABASE_PATH)
        records = get_records(connection)

        return {
            "success": True,
            "records": records,
            "total_records": len(records),
            "error": None,
        }

    except Exception as error:
        return {
            "success": False,
            "records": [],
            "total_records": 0,
            "error": str(error),
        }

    finally:
        if connection is not None:
            connection.close()


def render_filters_page() -> None:
    """Render the advanced filters page."""

    st.title("Advanced Filters")
    st.write(
        "Filter and organize saved research records "
        "using multiple criteria."
    )

    library_data = load_filterable_records()

    if not library_data["success"]:
        st.error(
            f"Could not load research records: "
            f"{library_data['error']}"
        )
        return

    records = library_data["records"]

    if not records:
        st.info(
            "Your research library is empty. "
            "Save some search results before applying filters."
        )
        return

    # Collect available filter options from actual records.
    sources = sorted({
        str(record["source"])
        for record in records
        if record.get("source")
    })

    languages = sorted({
        str(record["language"])
        for record in records
        if record.get("language")
    })

    content_types = sorted({
        str(record["content_type"])
        for record in records
        if record.get("content_type")
    })

    categories = sorted({
        str(record["metadata"]["category"])
        for record in records
        if isinstance(record.get("metadata"), dict)
        and record["metadata"].get("category")
    })

    st.subheader("Filter Options")

    with st.form("advanced_filters_form"):

        col1, col2 = st.columns(2)

        with col1:
            selected_sources = st.multiselect(
                "Sources",
                options=sources,
            )

            selected_languages = st.multiselect(
                "Languages",
                options=languages,
            )

            selected_content_types = st.multiselect(
                "Content Types",
                options=content_types,
            )

        with col2:
            selected_categories = st.multiselect(
                "Categories",
                options=categories,
            )

            min_score = st.slider(
                "Minimum Relevance Score",
                min_value=0.0,
                max_value=1.0,
                value=0.0,
                step=0.05,
            )

            sort_by = st.selectbox(
                "Sort By",
                options=[
                    "relevance",
                    "date",
                    "title",
                ],
            )

            descending = st.checkbox(
                "Descending Order",
                value=True,
            )

        st.subheader("Publication Date")

        date_col1, date_col2 = st.columns(2)

        with date_col1:
            start_date = st.date_input(
                "Start Date",
                value=None,
            )

        with date_col2:
            end_date = st.date_input(
                "End Date",
                value=None,
            )

        submitted = st.form_submit_button(
            "Apply Filters",
            type="primary",
        )

    if not submitted:
        st.info("Select your filters and click Apply Filters.")
        return

    if (
        start_date is not None
        and end_date is not None
        and start_date > end_date
    ):
        st.warning("Start date cannot be later than end date.")
        return

    try:
        filters_data = prepare_filters_page_data(
            records=records,
            sources=selected_sources or None,
            languages=selected_languages or None,
            content_types=selected_content_types or None,
            categories=selected_categories or None,
            start_date=start_date,
            end_date=end_date,
            min_score=min_score if min_score > 0 else None,
            sort_by=sort_by,
            descending=descending,
        )

        ui_state = build_filters_ui_state(
            filters_data=filters_data
        )

    except Exception as error:
        ui_state = build_filters_ui_state(error=error)

    if ui_state["status"] == "error":
        st.error(ui_state["message"])
        return

    if ui_state["status"] == "empty":
        st.info(ui_state["message"])
        return

    st.success(ui_state["message"])

    st.subheader("Filtered Research Records")

    for result in ui_state["results"]:
        render_result_card(result)
