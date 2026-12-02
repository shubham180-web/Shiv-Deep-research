"""Streamlit interface for the existing research pipeline."""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

st.set_page_config(page_title="Research Studio", page_icon="🔎", layout="wide")
load_dotenv(Path(__file__).with_name(".env"))

st.markdown(
    """
    <style>
    .block-container {max-width: 1060px; padding-top: 3rem;}
    .research-hero {
        background: radial-gradient(ellipse at 92% 0%, #344768 0%, transparent 60%),
                    linear-gradient(120deg, #101827, #1c2941);
        border: 1px solid #425575;
        border-radius: 22px;
        padding: clamp(1.6rem, 5vw, 3.2rem);
        margin-bottom: 1.5rem;
    }
    .research-hero h1 {
        color: #f8fafc; margin: 0; padding: 0;
        font-size: clamp(2.2rem, 6vw, 4.25rem); letter-spacing: -.055em;
    }
    .research-hero p {
        color: #cbd8eb; margin: .65rem 0 0; font-size: 1.03rem;
    }
    [data-testid="stForm"] {border-radius: 16px; padding: 1.1rem;}
    </style>
    <header class="research-hero">
        <h1>Research Studio</h1>
        <p>Turn a research question into a sourced report and a critic’s review.</p>
    </header>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Research workflow")
    st.markdown(
        "**Search** · Find relevant sources\n\n"
        "**Read** · Explore a selected source\n\n"
        "**Write** · Draft a structured report\n\n"
        "**Review** · Score the report and flag gaps"
    )
    st.divider()
    st.caption("Powered by Gemini and Tavily")

with st.form("research"):
    topic = st.text_area(
        "Research question",
        placeholder="How can I evaluate retrieval quality in a LangGraph RAG pipeline?",
        height=100,
    )
    submitted = st.form_submit_button("Run research", type="primary")

if submitted:
    topic = topic.strip()
    missing = [key for key in ("GOOGLE_API_KEY", "TAVILY_API_KEY") if not os.getenv(key)]
    if not topic:
        st.warning("Enter a research question to continue.")
    elif missing:
        st.error(f"Add {', '.join(missing)} to the .env file beside app.py.")
    else:
        try:
            with st.status("Research pipeline running…", expanded=True) as status:
                st.write("Finding sources, reading, drafting, and reviewing.")
                try:
                    from pipeline import run_research_pipeline

                    result = run_research_pipeline(topic)
                except Exception:
                    status.update(label="Research run failed", state="error")
                    raise
                status.update(label="Research complete", state="complete", expanded=False)
            st.session_state.result = (topic, result)
        except Exception as error:
            st.error(
                f"The pipeline returned {type(error).__name__}. "
                "Check your API credentials, model access, and network connection, then retry."
            )

if st.sidebar.button("Clear results", disabled="result" not in st.session_state):
    st.session_state.pop("result", None)
    st.rerun()

if "result" in st.session_state:
    result_topic, result = st.session_state.result
    st.text(result_topic)
    report_tab, review_tab, sources_tab, reading_tab = st.tabs(
        ["Report", "Critic review", "Search results", "Reader notes"]
    )
    with report_tab:
        st.download_button(
            "Download report",
            data=result["report"],
            file_name="research_report.md",
            mime="text/markdown",
        )
        st.markdown(result["report"])
    with review_tab:
        st.markdown(result["feedback"])
    with sources_tab:
        st.write(result["search_results"])
    with reading_tab:
        st.write(result["scraped_content"])
