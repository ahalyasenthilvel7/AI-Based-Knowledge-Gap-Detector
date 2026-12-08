
import streamlit as st
import json
import pandas as pd
import plotly.express as px

from modules.document_parser import (
    parse_document,
    extract_sections
)

from modules.concept_extractor import extract_concepts

from modules.gap_detector import detect_gaps

from modules.quality_analyzer import (
    analyze_quality,
    check_prerequisites
)

from modules.report_generator import generate_report


st.set_page_config(
    page_title="Knowledge Gap Detector",
    page_icon="🧠",
    layout="wide"
)


st.title("🧠 AI-Based Knowledge Gap Detector")

st.write(
    "Analyze technical documents and identify "
    "missing, shallow and covered concepts."
)


@st.cache_resource
def load_knowledge_base():

    with open(
        "data/reference_kb.json",
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


knowledge_base = load_knowledge_base()


st.sidebar.header("Project Settings")

st.sidebar.write(
    "Reference Knowledge Base: "
    + knowledge_base["title"]
)


uploaded_file = st.file_uploader(
    "Upload your technical document",
    type=["pdf", "docx", "txt"]
)


if uploaded_file:

    if st.button("Analyze Document"):

        try:

            with st.spinner("Analyzing document..."):

                text = parse_document(uploaded_file)

                sections = extract_sections(text)

                concepts = extract_concepts(text)

                gap_results = detect_gaps(
                    sections,
                    knowledge_base
                )

                quality_results = analyze_quality(
                    sections
                )

                warnings = check_prerequisites(
                    gap_results
                )

            st.session_state["gap_results"] = gap_results
            st.session_state["quality_results"] = quality_results
            st.session_state["warnings"] = warnings
            st.session_state["sections"] = sections
            st.session_state["concepts"] = concepts

            st.success("Analysis completed successfully!")

        except Exception as error:

            st.error(f"Analysis failed: {error}")


if "gap_results" in st.session_state:

    gap_results = st.session_state["gap_results"]
    quality_results = st.session_state["quality_results"]
    warnings = st.session_state["warnings"]
    concepts = st.session_state["concepts"]

    st.header("Analysis Dashboard")

    total = len(gap_results)

    missing = sum(
        x["status"] == "Missing"
        for x in gap_results
    )

    shallow = sum(
        x["status"] == "Shallow"
        for x in gap_results
    )

    covered = sum(
        x["status"] == "Covered"
        for x in gap_results
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Concepts", total)
    col2.metric("Missing", missing)
    col3.metric("Shallow", shallow)
    col4.metric("Covered", covered)

    st.subheader("Concept Coverage")

    df = pd.DataFrame(gap_results)

    st.dataframe(
        df[
            ["concept", "status", "similarity", "section"]
        ],
        use_container_width=True
    )

    chart = px.pie(
        df,
        names="status",
        title="Knowledge Coverage Distribution",
        hole=0.4
    )

    st.plotly_chart(
        chart,
        use_container_width=True
    )

    st.subheader("Extracted Concepts")

    st.write(", ".join(concepts[:100]))

    st.subheader("Readability Analysis")

    st.dataframe(
        pd.DataFrame(quality_results),
        use_container_width=True
    )

    st.subheader("Prerequisite Warnings")

    if warnings:

        for warning in warnings:
            st.warning(warning)

    else:
        st.success("No missing prerequisite warnings detected.")

    st.subheader("Recommended Improvements")

    for item in gap_results:

        if item["status"] == "Missing":

            st.error(
                f"Missing: {item['concept']}. "
                f"Add an explanation covering: "
                f"{item['description']}"
            )

        elif item["status"] == "Shallow":

            st.warning(
                f"Needs review: {item['concept']}. "
                f"Expand the explanation with: "
                f"{item['description']}"
            )

    if st.button("Generate PDF Report"):

        pdf_data = generate_report(
            gap_results,
            quality_results
        )

        st.download_button(
            "Download Gap Analysis Report",
            data=pdf_data,
            file_name="knowledge_gap_report.pdf",
            mime="application/pdf"
        )
