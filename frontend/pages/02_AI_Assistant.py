from html import escape

import streamlit as st
from components.api import api_get, api_post
from components.ui import empty_state, error_message, page_header, setup_page

setup_page("AI Assistant")
page_header(
    "GROUNDED INTELLIGENCE",
    "AI Assistant",
    "Explore your knowledge base with answers linked to exact source passages.",
    "✦",
)

try:
    docs = [document for document in api_get("/documents") if document["status"] == "indexed"]
    options = {"All indexed documents": None, **{document["name"]: document["id"] for document in docs}}
except Exception as exc:
    error_message(exc)
    docs, options = [], {"All indexed documents": None}

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

scope_col, context_col, new_col = st.columns([2.1, 1.1, 1], gap="medium")
with scope_col:
    selected = st.selectbox("Knowledge scope", options.keys(), help="Limit retrieval to one PDF or search the full library.")
with context_col:
    st.markdown(
        f"""
        <div class="context-indicator"><span>ACTIVE SOURCES</span><b>{len(docs)}</b><small>ready for retrieval</small></div>
        """,
        unsafe_allow_html=True,
    )
with new_col:
    st.write("")
    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.chat_messages = []
        st.session_state.conversation_id = None
        st.rerun()

st.markdown('<div class="chat-divider"></div>', unsafe_allow_html=True)

if not st.session_state.chat_messages:
    if docs:
        st.markdown(
            """
            <div class="assistant-welcome">
              <div class="assistant-orb">✦</div><h2>What would you like to understand?</h2>
              <p>I retrieve evidence before answering, then show you the exact pages used.</p>
              <div class="suggestion-grid">
                <div><b>Summarize a document</b><span>Get a cited overview of the key ideas</span></div>
                <div><b>Find a precise fact</b><span>Search across every indexed source</span></div>
                <div><b>Inspect a page</b><span>Ask “What is on page 6?”</span></div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        empty_state("✦", "Your assistant needs a source", "Index at least one text-based PDF to start a grounded conversation.")

for message in st.session_state.chat_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        citations = message.get("citations", [])
        if citations:
            st.caption(f"◉  {len(citations)} verified source{'s' if len(citations) != 1 else ''}")
        for citation in citations:
            with st.expander(f"{citation['document_name']}  ·  Page {citation['page_number']}"):
                st.markdown(f"> {escape(citation['excerpt'])}")
                st.caption(f"Chunk {citation['chunk_id']} · Relevance {citation['relevance_score']:.0%}")

question = st.chat_input("Ask anything about your documents…", disabled=not docs)
if question:
    st.session_state.chat_messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"), st.spinner("Searching sources and composing a grounded answer…"):
        try:
            result = api_post(
                "/chat/ask",
                json={
                    "question": question,
                    "conversation_id": st.session_state.conversation_id,
                    "document_id": options[selected],
                },
                timeout=180,
            )
            st.session_state.conversation_id = result["conversation_id"]
            st.markdown(result["answer"])
            st.caption(
                f"◉  {len(result['citations'])} verified source(s) · "
                f"Retrieved in {result['retrieval_ms']:.0f} ms"
            )
            st.session_state.chat_messages.append(
                {"role": "assistant", "content": result["answer"], "citations": result["citations"]}
            )
            for citation in result["citations"]:
                with st.expander(f"{citation['document_name']}  ·  Page {citation['page_number']}"):
                    st.markdown(f"> {escape(citation['excerpt'])}")
                    st.caption(f"Relevance {citation['relevance_score']:.0%}")
        except Exception as exc:
            error_message(exc)
