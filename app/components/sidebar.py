import streamlit as st


NAVIGATION_OPTIONS = (
    "Dashboard",
    "Research Search",
    "Filters",
    "NLP Analysis",
    "Research Library",
    "Search History",
)


def resolve_navigation(selected_page: str) -> str:
    """
    Validate the selected navigation page.

    Returns Dashboard when the selection is invalid.
    """
    if selected_page not in NAVIGATION_OPTIONS:
        return "Dashboard"

    return selected_page


def render_sidebar() -> str:
    """
    Render the application sidebar.

    Returns:
        str: The selected page name.
    """
    st.sidebar.title("🔬 Intelligent Research Assistant")
    st.sidebar.caption("Your research workspace")

    selected_page = st.sidebar.radio(
        "Navigation",
        options=NAVIGATION_OPTIONS,
        index=0,
    )

    return resolve_navigation(selected_page)
