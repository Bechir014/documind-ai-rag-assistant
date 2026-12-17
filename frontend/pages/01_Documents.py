from html import escape

import streamlit as st
from components.api import api_delete, api_get, api_post
from components.ui import empty_state, error_message, page_header, section_header, setup_page, status_badge

setup_page("Documents")
page_header(
    "KNOWLEDGE SOURCES",
    "Document library",
    "Build and maintain the trusted source layer behind every AI answer.",
    "▤",
)

with st.container(border=True):
    upload_copy, upload_action = st.columns([1.4, 2.6], gap="large")
    with upload_copy:
        st.markdown("### Add knowledge")
        st.caption("Upload one or several PDF files. Text, pages and source metadata are preserved automatically.")
        st.markdown('<span class="status-badge status-indexed"><i></i>25 MB max · PDF only</span>', unsafe_allow_html=True)
    with upload_action:
        uploaded = st.file_uploader(
            "Drop PDF files here",
            type=["pdf"],
            accept_multiple_files=True,
            label_visibility="collapsed",
        )
        if uploaded and st.button("Index selected documents", type="primary", use_container_width=True):
            progress = st.progress(0, text="Preparing secure ingestion…")
            for index, item in enumerate(uploaded, 1):
                try:
                    progress.progress((index - 1) / len(uploaded), text=f"Indexing {item.name}…")
                    api_post(
                        "/documents/upload",
                        files={"file": (item.name, item.getvalue(), "application/pdf")},
                        timeout=300,
                    )
                    st.toast(f"{item.name} is ready", icon="✅")
                except Exception as exc:
                    error_message(exc)
                progress.progress(index / len(uploaded), text="Knowledge base updated")
            st.rerun()

section_header("Your library", "Search, inspect and manage indexed sources", "LIVE INDEX")
search_col, count_col = st.columns([3, 1])
with search_col:
    search = st.text_input("Search library", placeholder="Search by document name…", label_visibility="collapsed")

try:
    documents = api_get("/documents", search=search or None)
    with count_col:
        st.markdown(
            f'<div class="library-count"><b>{len(documents)}</b><span>documents found</span></div>',
            unsafe_allow_html=True,
        )
    if not documents:
        empty_state("▤", "No documents found", "Upload a PDF or adjust your search to populate the library.")
    for doc in documents:
        with st.container(border=True):
            identity, stats, actions = st.columns([2.5, 1.6, 1], gap="medium")
            with identity:
                st.markdown(
                    f"""
                    <div class="document-title"><div class="doc-icon large">PDF</div><div>
                    <h3>{escape(doc['name'])}</h3><p>Added {doc['created_at'][:10]} · {doc['file_size']/1024:,.0f} KB</p></div></div>
                    """,
                    unsafe_allow_html=True,
                )
            with stats:
                st.markdown(
                    f"""
                    <div class="document-stats"><div><b>{doc['page_count']}</b><span>Pages</span></div>
                    <div><b>{doc['chunk_count']}</b><span>Chunks</span></div><div>{status_badge(doc['status'])}</div></div>
                    """,
                    unsafe_allow_html=True,
                )
            with actions:
                reindex, remove = st.columns(2)
                if reindex.button("↻", key=f"re-{doc['id']}", help="Re-index document", use_container_width=True):
                    with st.spinner("Re-indexing source…"):
                        api_post(f"/documents/{doc['id']}/reindex", timeout=300)
                    st.rerun()
                if remove.button("×", key=f"del-{doc['id']}", help="Delete document", use_container_width=True):
                    api_delete(f"/documents/{doc['id']}")
                    st.rerun()
            if doc.get("error_message"):
                st.warning(doc["error_message"], icon="⚠️")
            with st.expander("Inspect extracted text and metadata"):
                st.caption(f"Document ID · {doc['id']}")
                st.text((doc.get("extracted_text") or "No extracted text is available for this document.")[:5000])
except Exception as exc:
    error_message(exc)
