from html import escape

import streamlit as st
from components.api import API_URL, api_get
from components.ui import error_message, page_header, section_header, setup_page

setup_page("Settings")
page_header(
    "SYSTEM CONFIGURATION",
    "Settings",
    "Understand the active AI runtime, privacy boundary and knowledge configuration.",
    "⚙",
)

try:
    health = api_get("/health")
    provider = health["llm_provider"]
    provider_label = {"mock": "Demo retrieval", "ollama": "Ollama local", "openai": "OpenAI compatible"}.get(provider, provider)

    section_header("AI runtime", "The engine currently generating grounded answers", "ACTIVE CONFIGURATION")
    with st.container(border=True):
        provider_col, privacy_col, endpoint_col = st.columns(3, gap="large")
        with provider_col:
            st.markdown(
                f'<div class="setting-tile"><i class="setting-icon ai">✦</i><span>GENERATION PROVIDER</span><b>{escape(provider_label)}</b><small>Active answer engine</small></div>',
                unsafe_allow_html=True,
            )
        with privacy_col:
            st.markdown(
                '<div class="setting-tile"><i class="setting-icon privacy">◉</i><span>PRIVACY MODE</span><b>Local-first</b><small>Embeddings stay on device</small></div>',
                unsafe_allow_html=True,
            )
        with endpoint_col:
            st.markdown(
                f'<div class="setting-tile"><i class="setting-icon endpoint">⌁</i><span>ENVIRONMENT</span><b>{escape(health["mode"]).title()}</b><small>{escape(API_URL)}</small></div>',
                unsafe_allow_html=True,
            )

    section_header("Provider architecture", "How DocuMind balances quality, cost and privacy")
    providers = [
        ("Ollama local", "Recommended", "Private generative answers on your machine", provider == "ollama"),
        ("OpenAI compatible", "Optional", "Cloud quality through a configurable endpoint", provider == "openai"),
        ("Demo retrieval", "Fallback", "Zero-cost extractive answers for testing", provider == "mock"),
    ]
    for name, badge, description, active in providers:
        state = '<span class="active-provider">ACTIVE</span>' if active else '<span class="inactive-provider">AVAILABLE</span>'
        st.markdown(
            f"""
            <div class="provider-row"><div class="provider-logo">{name[0]}</div><div><b>{name}</b><small>{description}</small></div>
            <span class="provider-type">{badge}</span>{state}</div>
            """,
            unsafe_allow_html=True,
        )

    st.info(
        "Secrets and provider settings are read from environment variables. Restart the API after changing them.",
        icon="🔐",
    )
except Exception as exc:
    error_message(exc)
