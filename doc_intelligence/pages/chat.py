"""
pages/chat.py - Chat with document using Groq + FAISS RAG
"""

import streamlit as st
from utils.ai_generator import chat_with_document
from utils.document_processor import get_relevant_context


def render():
    st.markdown("""
    <div class="page-header">
        <div class="page-title">💬 Chat with Your Document</div>
        <div class="page-subtitle">Ask anything — powered by Groq (Free) + FAISS Retrieval</div>
    </div>
    """, unsafe_allow_html=True)

    if "vectorstore" not in st.session_state:
        st.markdown("""
        <div class="upload-zone">
            <div class="upload-icon">📄</div>
            <div class="upload-title">No document loaded</div>
            <div class="upload-sub">Please go to Home & Upload and upload a PDF first</div>
        </div>
        """, unsafe_allow_html=True)
        return

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    # Suggested questions
    if len(st.session_state["chat_history"]) == 0:
        st.markdown("#### 💡 Try asking:")
        cols = st.columns(2)
        suggestions = [
            "What is the main topic of this document?",
            "Summarize the key findings in 3 points",
            "What are the most important concepts here?",
            "Are there any conclusions or recommendations?",
        ]
        for i, suggestion in enumerate(suggestions):
            with cols[i % 2]:
                if st.button(f"💬 {suggestion}", key=f"suggest_{i}", use_container_width=True):
                    st.session_state["pending_question"] = suggestion
                    st.rerun()

    # Display chat history
    if st.session_state["chat_history"]:
        chat_html = '<div class="chat-container">'
        for msg in st.session_state["chat_history"]:
            if msg["role"] == "user":
                chat_html += f"""
                <div class="chat-message">
                    <div class="chat-avatar avatar-user">👤</div>
                    <div class="chat-bubble bubble-user">{msg['content']}</div>
                </div>"""
            else:
                chat_html += f"""
                <div class="chat-message">
                    <div class="chat-avatar avatar-ai">🤖</div>
                    <div class="chat-bubble bubble-ai">{msg['content'].replace(chr(10), '<br>')}</div>
                </div>"""
        chat_html += '</div>'
        st.markdown(chat_html, unsafe_allow_html=True)

    # Input
    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_input(
            "Ask a question...",
            key="chat_input",
            placeholder="e.g. What are the main conclusions?",
            label_visibility="collapsed"
        )
    with col2:
        send_btn = st.button("Send →", use_container_width=True)

    if "pending_question" in st.session_state:
        user_input = st.session_state.pop("pending_question")
        send_btn = True

    if (send_btn or user_input) and user_input:
        st.session_state["chat_history"].append({"role": "user", "content": user_input})

        with st.spinner("🤔 Thinking..."):
            # Get relevant context from FAISS
            context = get_relevant_context(
                st.session_state["vectorstore"],
                user_input,
                k=4
            )
            # If FAISS context empty, fallback to full document text
            if not context:
                context = st.session_state.get("document_text", "")

            answer = chat_with_document(
                question=user_input,
                context_text=context,
                chat_history=st.session_state["chat_history"][:-1]
            )

        st.session_state["chat_history"].append({"role": "assistant", "content": answer})
        st.rerun()

    if st.session_state.get("chat_history"):
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([3, 1, 3])
        with col2:
            if st.button("🗑️ Clear Chat", use_container_width=True):
                st.session_state["chat_history"] = []
                st.rerun()

    with st.expander("⚙️ How RAG Works"):
        st.markdown("""
        1. **Chunking** — PDF split into 1000-character overlapping chunks
        2. **Embedding** — Each chunk converted to vector using `all-MiniLM-L6-v2` (FREE)
        3. **FAISS Index** — Vectors stored for fast similarity search
        4. **Retrieval** — Your question fetches top-4 most relevant chunks
        5. **Generation** — Groq LLaMA 3 uses those chunks to answer accurately
        
        This prevents hallucination by grounding answers in your document! 🎯
        """)
