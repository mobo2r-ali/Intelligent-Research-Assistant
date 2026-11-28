import sys
from pathlib import Path

# Resolve project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent

# Prevent app.py from shadowing the app package
sys.path[:] = [
    path
    for path in sys.path
    if Path(path or ".").resolve() != APP_DIR
]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from app.config import (
    APP_TITLE,
    APP_ICON,
    PAGE_LAYOUT,
)

from app.pages.dashboard import render_dashboard
from app.pages.search import render_search_page
from app.pages.filters import render_filters_page
from app.pages.analysis import render_analysis_page
from app.pages.library import render_library_page
from app.pages.history import render_history_page


def build_navigation_pages():
    """Create the six application pages."""

    return [
        st.Page(
            render_dashboard,
            title="Dashboard",
            icon="📊",
            default=True,
        ),
        st.Page(
            render_search_page,
            title="Research Search",
            icon="🔍",
        ),
        st.Page(
            render_filters_page,
            title="Filters",
            icon="🎛️",
        ),
        st.Page(
            render_analysis_page,
            title="NLP Analysis",
            icon="🧠",
        ),
        st.Page(
            render_library_page,
            title="Research Library",
            icon="📚",
        ),
        st.Page(
            render_history_page,
            title="Search History",
            icon="🕘",
        ),
    ]


def run_application() -> None:
    """Configure and run the Streamlit application."""

    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout=PAGE_LAYOUT,
    )

    # Custom sidebar header
    st.sidebar.title("🔬 Intelligent Research Assistant")
    st.sidebar.caption("Your research workspace")

    # Native Streamlit navigation
    pages = build_navigation_pages()

    navigation = st.navigation(
        pages,
        position="sidebar",
        expanded=True,
    )

    navigation.run()


if __name__ == "__main__":
    run_application()
