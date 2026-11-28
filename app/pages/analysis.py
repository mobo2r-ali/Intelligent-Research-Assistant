"""NLP and AI analysis page."""

import streamlit as st

from app.analysis import analyze_research_text


def render_analysis_page() -> None:
    """Render the NLP and AI analysis page."""

    st.title("🧠 NLP & AI Analysis")

    st.write(
        "Analyze research text using natural language processing "
        "and artificial intelligence."
    )

    with st.form("nlp_analysis_form"):

        text = st.text_area(
            "Enter research text",
            height=250,
            placeholder="Paste your research text here..."
        )

        top_n = st.slider(
            "Number of keywords",
            min_value=5,
            max_value=20,
            value=10
        )

        submitted = st.form_submit_button(
            "Analyze Text",
            type="primary"
        )

    if not submitted:
        st.info("Enter text and click Analyze Text to begin.")
        return

    if not text.strip():
        st.warning("Please enter some text before analysis.")
        return

    try:
        with st.spinner("Analyzing text..."):
            result = analyze_research_text(
                text=text,
                document_id="STREAMLIT-ANALYSIS",
                top_n=top_n
            )

        st.success("Text analysis completed successfully.")

        st.divider()
        st.subheader("Language Detection")
        st.write(f"Detected language: **{result['language']}**")

        st.divider()
        st.subheader("Text Statistics")

        statistics = result["statistics"]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Words", statistics["word_count"])
        col2.metric("Sentences", statistics["sentence_count"])
        col3.metric("Unique Words", statistics["unique_word_count"])
        col4.metric(
            "Average Word Length",
            statistics["average_word_length"]
        )

        st.caption(
            f"Characters: {statistics['character_count']} | "
            f"Tokens: {len(result['tokens'])} | "
            f"Filtered tokens: {len(result['filtered_tokens'])}"
        )

        st.divider()
        st.subheader("TF-IDF Keywords")

        if result["keywords"]:
            st.dataframe(
                result["keywords"],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No keywords could be extracted.")

        st.divider()
        st.subheader("Named Entities")

        if result["entities"]:
            st.dataframe(
                result["entities"],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info(
                "No named entities were detected. "
                "The current NER model primarily supports English."
            )

        with st.expander("View processed tokens"):
            st.write("**Original tokens**")
            st.write(result["tokens"])

            st.write("**Filtered tokens**")
            st.write(result["filtered_tokens"])

            st.write("**Normalized tokens**")
            st.write(result["normalized_tokens"])

    except Exception as error:
        st.error(f"Analysis failed: {error}")
