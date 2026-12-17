import pandas as pd
import plotly.express as px
import streamlit as st
from components.api import api_get
from components.ui import empty_state, error_message, metric_card, page_header, section_header, setup_page

setup_page("Analytics")
page_header(
    "OBSERVABILITY",
    "Analytics & monitoring",
    "A live, evidence-based view of ingestion, retrieval and answer performance.",
    "⌁",
)

try:
    data = api_get("/analytics/overview")
    cols = st.columns(4, gap="medium")
    metrics = [
        ("Documents", data["total_documents"], "Uploaded sources", "▤", "blue"),
        ("Questions", data["total_questions"], "All-time requests", "✦", "violet"),
        ("Avg. retrieval", f"{data['avg_retrieval_ms']:.0f} ms", "Vector search latency", "⌁", "green"),
        ("Avg. response", f"{data['avg_response_ms']:.0f} ms", "End-to-end latency", "◷", "orange"),
    ]
    for col, metric in zip(cols, metrics, strict=True):
        col.markdown(metric_card(*metric), unsafe_allow_html=True)

    section_header("Knowledge health", "Real application events — never synthetic data", "LIVE TELEMETRY")
    left, right = st.columns([1.1, 1], gap="large")
    statuses = pd.DataFrame(
        [{"Status": key.replace("_", " ").title(), "Documents": value} for key, value in data["documents_by_status"].items()]
    )
    chart_template = {
        "layout": {
            "font": {"family": "DM Sans", "color": "#667085"},
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(0,0,0,0)",
        }
    }
    with left, st.container(border=True):
        st.markdown("### Ingestion status")
        st.caption("Distribution of documents by processing state")
        if not statuses.empty:
            figure = px.pie(
                statuses,
                values="Documents",
                names="Status",
                hole=.68,
                color_discrete_sequence=["#3b6ff5", "#8b6cf6", "#f79009", "#f04438"],
            )
            figure.update_traces(textposition="outside", textinfo="label+value", marker_line_width=0)
            figure.update_layout(template=chart_template, showlegend=False, margin=dict(l=20, r=20, t=20, b=20), height=300)
            st.plotly_chart(figure, use_container_width=True, config={"displayModeBar": False})
        else:
            empty_state("⌁", "No ingestion events", "Upload a document to begin measuring knowledge health.")

    with right, st.container(border=True):
        st.markdown("### Knowledge composition")
        st.caption("Indexed pages compared with semantic chunks")
        frame = pd.DataFrame(
            {"Layer": ["Indexed pages", "Semantic chunks"], "Count": [data["total_pages"], data["total_chunks"]]}
        )
        figure = px.bar(
            frame,
            x="Layer",
            y="Count",
            color="Layer",
            color_discrete_sequence=["#3b6ff5", "#8b6cf6"],
            text_auto=True,
        )
        figure.update_traces(marker_cornerradius=8, width=.55)
        figure.update_layout(
            template=chart_template,
            showlegend=False,
            margin=dict(l=15, r=15, t=30, b=15),
            height=300,
            yaxis=dict(showgrid=True, gridcolor="#edf0f5", title=None),
            xaxis_title=None,
        )
        st.plotly_chart(figure, use_container_width=True, config={"displayModeBar": False})

    with st.container(border=True):
        st.markdown(
            f"""
            <div class="quality-strip"><div><span>QUERY RELIABILITY</span><b>{data['failed_queries']} failed requests</b></div>
            <div><span>INDEX COVERAGE</span><b>{data['total_pages']} searchable pages</b></div>
            <div><span>RETRIEVAL DENSITY</span><b>{data['total_chunks']} evidence chunks</b></div></div>
            """,
            unsafe_allow_html=True,
        )
except Exception as exc:
    error_message(exc)
