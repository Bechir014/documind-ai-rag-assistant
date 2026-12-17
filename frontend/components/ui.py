from html import escape
from pathlib import Path

import streamlit as st


def setup_page(title: str) -> None:
    st.set_page_config(page_title=f"{title} · DocuMind AI", page_icon="◈", layout="wide")
    css = Path(__file__).parents[1] / "styles" / "app.css"
    st.markdown(f"<style>{css.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
    with st.sidebar:
        st.markdown(
            """
            <div class="brand-lockup">
              <div class="brand-mark"><span></span><span></span><span></span></div>
              <div><b>DocuMind</b><small>AI KNOWLEDGE OS</small></div>
            </div>
            <div class="workspace-pill"><span>W</span><div><b>My workspace</b><small>Personal knowledge base</small></div></div>
            <div class="nav-label">WORKSPACE</div>
            """,
            unsafe_allow_html=True,
        )
        st.page_link("Home.py", label="⌂  Overview")
        st.page_link("pages/01_Documents.py", label="▤  Documents")
        st.page_link("pages/02_AI_Assistant.py", label="✦  AI Assistant")
        st.page_link("pages/03_Analytics.py", label="⌁  Analytics")
        st.markdown('<div class="nav-label settings-label">SYSTEM</div>', unsafe_allow_html=True)
        st.page_link("pages/04_Settings.py", label="⚙  Settings")
        st.markdown(
            """
            <div class="sidebar-footer">
              <div class="status-line"><i></i><span>All systems operational</span></div>
              <small>Local-first · Private by design</small>
            </div>
            """,
            unsafe_allow_html=True,
        )


def page_header(kicker: str, title: str, description: str, icon: str = "✦") -> None:
    st.markdown(
        f"""
        <div class="page-header">
          <div class="page-icon">{icon}</div>
          <div><div class="page-kicker">{escape(kicker)}</div><h1>{escape(title)}</h1><p>{escape(description)}</p></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, description: str = "", action: str = "") -> None:
    st.markdown(
        f"""
        <div class="section-heading"><div><h2>{escape(title)}</h2><p>{escape(description)}</p></div>
        {f'<span>{escape(action)}</span>' if action else ''}</div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value, hint: str = "", icon: str = "↗", tone: str = "blue") -> str:
    return f"""
    <div class="metric-card"><div class="metric-top"><span>{escape(label)}</span><i class="tone-{tone}">{icon}</i></div>
    <strong>{escape(str(value))}</strong><small>{escape(hint)}</small></div>
    """


def status_badge(status: str) -> str:
    labels = {"indexed": "Ready", "processing": "Processing", "failed": "Failed", "ocr_required": "OCR needed"}
    safe_status = status if status in labels else "processing"
    return f'<span class="status-badge status-{safe_status}"><i></i>{labels[safe_status]}</span>'


def empty_state(icon: str, title: str, description: str) -> None:
    st.markdown(
        f'<div class="empty-state"><div>{icon}</div><h3>{escape(title)}</h3><p>{escape(description)}</p></div>',
        unsafe_allow_html=True,
    )


def error_message(exc: Exception) -> None:
    st.error(f"DocuMind could not complete this action: {exc}", icon="⚠️")
