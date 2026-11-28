"""Reusable search result card component."""

from typing import Any

import streamlit as st

from app.library import save_library_record


def prepare_search_result_card(
    result: dict[str, Any],
) -> dict[str, Any]:
    """Prepare a search result for UI rendering."""

    title = str(result.get("title") or "Untitled")
    snippet = str(result.get("snippet") or "")
    source = str(result.get("source") or "Unknown")
    domain = str(result.get("domain") or "")
    url = str(result.get("url") or "")

    score = result.get("relevance_score")
    if score is not None:
        score = float(score)

    return {
        "title": title,
        "snippet": snippet[:350] + ("..." if len(snippet) > 350 else ""),
        "source": source,
        "domain": domain,
        "url": url,
        "relevance_score": score,
        "record_id": result.get("id") or result.get("record_id"),
        "lexical_score": result.get("lexical_score"),
        "semantic_score": result.get("semantic_score"),
        "combined_score": result.get("combined_score"),
    }


def render_result_card(result: dict[str, Any]) -> None:
    """Render a search result with a Save to Library action."""

    card = prepare_search_result_card(result)

    with st.container(border=True):
        st.subheader(card["title"])

        metadata = card["source"]

        if card["domain"]:
            metadata += f" · {card['domain']}"

        st.caption(metadata)

        if card["combined_score"] is not None:
            st.metric(
                label="Combined Relevance",
                value=f"{float(card['combined_score']):.3f}",
            )

        elif card["relevance_score"] is not None:
            st.caption(
                f"Relevance score: {float(card['relevance_score']):.2f}"
            )

        score_details = []

        if card["lexical_score"] is not None:
            score_details.append(
                f"Lexical: {float(card['lexical_score']):.3f}"
            )

        if card["semantic_score"] is not None:
            score_details.append(
                f"Semantic: {float(card['semantic_score']):.3f}"
            )

        if score_details:
            st.caption(" | ".join(score_details))

        if card["snippet"]:
            st.write(card["snippet"])

        if card["url"]:
            st.markdown(
                f"[Open original source]({card['url']})"
            )

        record_id = card["record_id"]

        if record_id:
            if st.button(
                "Save to Library",
                key=f"save_library_{record_id}",
                type="secondary",
            ):
                save_result = save_library_record(result)

                if save_result["saved"]:
                    st.success("Article saved to your Library.")

                elif save_result["already_saved"]:
                    st.info("This article is already in your Library.")

                else:
                    st.error(
                        f"Could not save article: {save_result['message']}"
                    )
        else:
            st.warning("This result has no valid record ID.")
