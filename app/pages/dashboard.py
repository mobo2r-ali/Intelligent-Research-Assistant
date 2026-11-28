"""Main dashboard page."""

import streamlit as st

from app.database import get_database_stats
from app.components.metrics import render_dashboard_metrics
from src.database import get_connection, get_records


def build_dashboard_data() -> dict:
    """Collect data required by the dashboard."""

    stats = get_database_stats()

    if not stats["database_connected"]:
        return {
            "available": False,
            "error": stats.get("error", "Database unavailable"),
            "metrics": {},
            "recent_records": [],
        }

    connection = get_connection(stats["database_path"])

    try:
        recent_records = get_records(connection, limit=5)
    finally:
        connection.close()

    return {
        "available": True,
        "metrics": {
            "records": stats["records_count"],
            "history": stats["history_count"],
            "status": "Connected",
        },
        "recent_records": recent_records,
    }


def render_dashboard() -> None:
    """Render the main dashboard page."""

    st.title("🔬 Intelligent Research Assistant")

    st.write(
        "Search, analyze, organize, and manage scientific "
        "research from multiple sources."
    )

    dashboard_data = build_dashboard_data()

    if not dashboard_data["available"]:
        st.error(
            f"Database connection failed: "
            f"{dashboard_data['error']}"
        )
        return

    render_dashboard_metrics(dashboard_data["metrics"])

    st.divider()
    st.subheader("Recent Research")

    recent_records = dashboard_data["recent_records"]

    if not recent_records:
        st.info(
            "No research records have been saved yet. "
            "Start by searching for a research topic."
        )
        return

    for record in recent_records:
        with st.container(border=True):
            st.markdown(
                f"**{record.get('title') or 'Untitled'}**"
            )

            source = record.get("source") or "Unknown"
            published_date = (
                record.get("published_date") or "Date unknown"
            )

            st.caption(
                f"Source: {source} · Published: {published_date}"
            )

            snippet = record.get("snippet") or ""

            if snippet:
                st.write(snippet[:350])
