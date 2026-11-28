"""Reusable dashboard metric components."""

import streamlit as st


def render_dashboard_metrics(metrics: dict) -> None:
    """Render the main dashboard metrics."""

    col1, col2, col3 = st.columns(3)

    col1.metric(
        label="Database Status",
        value=metrics["status"],
    )

    col2.metric(
        label="Research Records",
        value=metrics["records"],
    )

    col3.metric(
        label="Search History",
        value=metrics["history"],
    )
