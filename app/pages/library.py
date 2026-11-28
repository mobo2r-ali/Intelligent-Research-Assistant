"""Research library page."""

import streamlit as st

from app.config import DATABASE_PATH
from src.database import (
    get_connection,
    get_records,
    get_record,
    delete_record,
)
from src.filtering import search_records


def prepare_library_data(
    records: list[dict],
    query: str = "",
) -> dict:
    """Prepare research records for display."""

    if not isinstance(records, list):
        raise TypeError("records must be a list")

    if not isinstance(query, str):
        raise TypeError("query must be a string")

    if not all(isinstance(record, dict) for record in records):
        raise TypeError("all records must be dictionaries")

    if query.strip():
        filtered_records = search_records(
            records=records,
            query=query.strip(),
            fields=[
                "title",
                "snippet",
                "content",
                "source",
                "domain",
                "author",
            ],
        )
    else:
        filtered_records = records.copy()

    return {
        "total_records": len(records),
        "filtered_count": len(filtered_records),
        "records": filtered_records,
        "query": query.strip(),
        "is_empty": len(filtered_records) == 0,
    }


def load_library_records() -> dict:
    """Load research records from SQLite."""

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


def delete_library_record(record_id: str) -> dict:
    """Delete a research record from the database."""

    connection = None

    try:
        connection = get_connection(DATABASE_PATH)
        deleted_count = delete_record(connection, record_id)

        return {
            "success": deleted_count > 0,
            "deleted_count": deleted_count,
            "error": None,
        }

    except Exception as error:
        return {
            "success": False,
            "deleted_count": 0,
            "error": str(error),
        }

    finally:
        if connection is not None:
            connection.close()


def render_library_page() -> None:
    """Render the Research Library page."""

    st.title("📚 Research Library")

    st.write(
        "Browse, search, inspect, and manage your saved research records."
    )

    library_data = load_library_records()

    if not library_data["success"]:
        st.error(
            f"Unable to load research library: {library_data['error']}"
        )
        return

    records = library_data["records"]

    st.metric(
        "Total Saved Research Records",
        library_data["total_records"],
    )

    st.divider()

    query = st.text_input(
        "Search your research library",
        placeholder="Search by title, content, source, or author...",
    )

    prepared = prepare_library_data(records, query)

    if not records:
        st.info(
            "Your research library is empty. "
            "Save research results from the Search page to get started."
        )
        return

    if prepared["is_empty"]:
        st.warning("No research records match your search.")
        return

    st.caption(
        f"Showing {prepared['filtered_count']} of "
        f"{prepared['total_records']} records."
    )

    for index, record in enumerate(prepared["records"]):

        record_id = record.get("record_id")

        title = record.get("title") or "Untitled"
        source = record.get("source") or "Unknown"
        published_date = record.get("published_date") or "Date unknown"
        snippet = record.get("snippet") or ""
        url = record.get("url") or ""

        with st.container(border=True):

            st.subheader(title)

            st.caption(
                f"Source: {source} · Published: {published_date}"
            )

            if snippet:
                st.write(snippet[:350])

            if url:
                st.markdown(f"[Open original source]({url})")

            with st.expander("View research details"):

                connection = None

                try:
                    connection = get_connection(DATABASE_PATH)
                    full_record = get_record(connection, record_id)

                    if full_record is None:
                        st.warning("This record is no longer available.")
                    else:
                        for field, value in full_record.items():
                            if field == "content" and value:
                                st.markdown("**Full Content**")
                                st.write(value)
                            elif value is not None:
                                st.markdown(f"**{field}:** {value}")

                except Exception as error:
                    st.error(f"Unable to retrieve record: {error}")

                finally:
                    if connection is not None:
                        connection.close()

            if record_id:
                confirm_key = f"confirm_delete_{record_id}"

                confirmed = st.checkbox(
                    "I confirm that I want to delete this record",
                    key=confirm_key,
                )

                if st.button(
                    "Delete Record",
                    key=f"delete_{record_id}_{index}",
                    disabled=not confirmed,
                ):
                    deletion = delete_library_record(record_id)

                    if deletion["success"]:
                        st.success("Research record deleted successfully.")
                        st.rerun()
                    else:
                        st.error(
                            deletion.get("error")
                            or "Record could not be deleted."
                        )
