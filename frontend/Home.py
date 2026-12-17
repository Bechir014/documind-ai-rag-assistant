from html import escape

import streamlit as st
from components.api import api_get
from components.ui import error_message, metric_card, page_header, section_header, setup_page, status_badge

setup_page("Overview")
page_header(
    "INTELLIGENT DOCUMENT WORKSPACE",
    "Welcome back",
    "Turn complex documents into grounded, verifiable knowledge.",
    "◈",
)

try:
    analytics = api_get("/analytics/overview")
    documents = api_get("/documents")
    conversations = api_get("/conversations")
    health = api_get("/health")

    st.markdown(
        """
        <div class="hero"><div class="orb"></div><div class="hero-kicker">YOUR KNOWLEDGE, ACTIVATED</div>
        <h2>Ask better questions.<br>Get answers you can trust.</h2>
        <p>DocuMind combines semantic retrieval, local AI and page-level citations to transform every PDF into an auditable source of insight.</p>
        <div class="hero-actions"><span class="hero-chip"><i></i> Private & local-first</span>
        <span class="hero-chip">◉ Citation grounded</span><span class="hero-chip">✦ AI powered</span></div></div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(4, gap="medium")
    metrics = [
        ("Documents", analytics["total_documents"], "Files in your knowledge base", "▤", "blue"),
        ("Indexed pages", analytics["total_pages"], "Searchable source pages", "◎", "violet"),
        ("Knowledge chunks", analytics["total_chunks"], "Semantic evidence blocks", "⌁", "green"),
        ("Questions asked", analytics["total_questions"], "Grounded conversations", "✦", "orange"),
    ]
    for col, item in zip(cols, metrics, strict=True):
        col.markdown(metric_card(*item), unsafe_allow_html=True)

    left, right = st.columns([1.58, 1], gap="large")
    with left:
        section_header("Recent documents", "Your latest knowledge sources", "DOCUMENT LIBRARY")
        with st.container(border=True):
            if documents:
                for doc in documents[:5]:
                    st.markdown(
                        f"""
                        <div class="doc-line"><div class="doc-icon">PDF</div>
                        <div class="doc-main"><b>{escape(doc['name'])}</b><small>{doc['page_count']} pages · {doc['chunk_count']} chunks</small></div>
                        <div class="doc-meta">{doc['created_at'][:10]}<br>{status_badge(doc['status'])}</div></div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown(
                    '<div class="empty-state"><div>▤</div><h3>No documents yet</h3><p>Upload a PDF to create your first knowledge source.</p></div>',
                    unsafe_allow_html=True,
                )
            st.page_link("pages/01_Documents.py", label="Open document library  →")

    with right:
        section_header("System pulse", "Live workspace status", "REAL TIME")
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="system-card"><div class="system-row"><span><i class="online-dot"></i>API service</span><b>Operational</b></div>
                <div class="system-row"><span>AI provider</span><b>{escape(health['llm_provider']).upper()}</b></div>
                <div class="system-row"><span>Environment</span><b>{escape(health['mode']).title()}</b></div>
                <div class="system-row"><span>Conversations</span><b>{len(conversations)} saved</b></div>
                <div class="system-row"><span>Failed queries</span><b>{analytics['failed_queries']}</b></div></div>
                """,
                unsafe_allow_html=True,
            )
            st.page_link("pages/02_AI_Assistant.py", label="Start a grounded conversation  →")
except Exception as exc:
    error_message(exc)
