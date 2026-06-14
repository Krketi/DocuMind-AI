"""
pages/home.py - Landing page with document upload
"""

import streamlit as st
from utils.document_processor import load_and_process_pdf, create_vector_store, extract_metadata


def render():
    # Hero Section
    st.markdown("""
    <div class="hero-section">
        <div class="hero-badge">🚀 AI-Powered · Claude API · LangChain RAG</div>
        <h1 class="hero-title">DocuMind AI</h1>
        <p class="hero-subtitle">
            Upload any PDF or document — instantly get summaries, chat with it, 
            generate quizzes, and extract voice notes using cutting-edge AI.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Feature cards
    st.markdown("""
    <div class="feature-grid">
        <div class="feature-card">
            <div class="feature-icon">💬</div>
            <div class="feature-title">Chat with Doc</div>
            <div class="feature-desc">Ask any question about your document using RAG + Claude AI</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">📋</div>
            <div class="feature-title">Smart Summary</div>
            <div class="feature-desc">Get executive summaries, key points & important facts instantly</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">❓</div>
            <div class="feature-title">Quiz Generator</div>
            <div class="feature-desc">Auto-generate MCQs and flashcards to test your understanding</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🎤</div>
            <div class="feature-title">Voice to Notes</div>
            <div class="feature-desc">Record lectures, auto-transcribe & extract structured notes</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Upload Section
    st.markdown("""
    <div class="page-header">
        <div class="page-title">📂 Upload Your Document</div>
        <div class="page-subtitle">Supported formats: PDF (max 50MB)</div>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Drop your PDF here",
        type=["pdf"],
        help="Upload any PDF: textbook, contract, research paper, lecture notes...",
        label_visibility="collapsed"
    )

    if uploaded_file is not None:
        # Check if this is a new file
        is_new_file = (
            "uploaded_file_name" not in st.session_state or
            st.session_state.get("uploaded_file_name") != uploaded_file.name
        )

        if is_new_file:
            with st.spinner("🔄 Processing document... Building vector index..."):
                # Process PDF
                chunks = load_and_process_pdf(uploaded_file)

                if chunks:
                    # Create vector store
                    vectorstore = create_vector_store(chunks)

                    if vectorstore:
                        # Store in session state
                        st.session_state["chunks"] = chunks
                        st.session_state["vectorstore"] = vectorstore
                        st.session_state["uploaded_file_name"] = uploaded_file.name
                        st.session_state["document_text"] = " ".join([c.page_content for c in chunks])
                        st.session_state["metadata"] = extract_metadata(chunks)
                        st.session_state["chat_history"] = []

                        st.success(f"✅ Document processed successfully!")

        # Show document info
        if "metadata" in st.session_state:
            meta = st.session_state["metadata"]

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-value">{meta['total_pages']}</div>
                    <div class="metric-label">Pages</div>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-value">{meta['word_count']:,}</div>
                    <div class="metric-label">Words</div>
                </div>
                """, unsafe_allow_html=True)
            with col3:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-value">{meta['total_chunks']}</div>
                    <div class="metric-label">Text Chunks</div>
                </div>
                """, unsafe_allow_html=True)
            with col4:
                read_time = max(1, meta['word_count'] // 200)
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-value">{read_time}m</div>
                    <div class="metric-label">Read Time</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
            <div style="text-align:center; padding: 20px;">
                <div class="status-pill">✓ Document Ready — Use the sidebar to explore features</div>
            </div>
            """, unsafe_allow_html=True)

            # Tech stack display
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
            <div style="text-align: center; margin-top: 20px;">
                <span class="tech-tag">Claude 3 Haiku</span>
                <span class="tech-tag">LangChain RAG</span>
                <span class="tech-tag">FAISS VectorDB</span>
                <span class="tech-tag">HuggingFace Embeddings</span>
                <span class="tech-tag">Whisper ASR</span>
                <span class="tech-tag">PyPDF</span>
            </div>
            """, unsafe_allow_html=True)

    else:
        # Empty state
        st.markdown("""
        <div class="upload-zone" style="margin-top: 20px;">
            <div class="upload-icon">📄</div>
            <div class="upload-title">No document uploaded yet</div>
            <div class="upload-sub">Upload a PDF above to get started with all AI features</div>
        </div>
        """, unsafe_allow_html=True)

        # Sample use cases
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### 💡 Perfect for:")
        cols = st.columns(3)
        use_cases = [
            ("📚", "Students", "Textbooks, lecture notes, research papers"),
            ("⚖️", "Professionals", "Contracts, reports, legal documents"),
            ("🔬", "Researchers", "Scientific papers, literature reviews"),
        ]
        for col, (icon, title, desc) in zip(cols, use_cases):
            with col:
                st.markdown(f"""
                <div class="summary-card" style="text-align:center;">
                    <div style="font-size:2rem;">{icon}</div>
                    <div style="font-family:'Syne',sans-serif; font-weight:700; color:#f0f0ff; margin: 8px 0 4px;">{title}</div>
                    <div style="font-size:0.82rem; color:#8888aa;">{desc}</div>
                </div>
                """, unsafe_allow_html=True)
