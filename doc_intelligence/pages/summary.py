"""
pages/summary.py - Document summary and key points extraction
"""

import streamlit as st
from utils.ai_generator import generate_summary, generate_flashcards


def render():
    st.markdown("""
    <div class="page-header">
        <div class="page-title">📋 Summary & Key Points</div>
        <div class="page-subtitle">AI-powered document analysis — get the essence without reading everything</div>
    </div>
    """, unsafe_allow_html=True)

    if "document_text" not in st.session_state:
        st.markdown("""
        <div class="upload-zone">
            <div class="upload-icon">📄</div>
            <div class="upload-title">No document loaded</div>
            <div class="upload-sub">Go to Home & Upload to upload a PDF first</div>
        </div>
        """, unsafe_allow_html=True)
        return

    col1, col2 = st.columns([2, 1])
    with col1:
        generate_btn = st.button("🚀 Generate Full Analysis", use_container_width=True)
    with col2:
        flashcard_btn = st.button("🃏 Generate Flashcards", use_container_width=True)

    # Generate Summary
    if generate_btn or "summary_data" in st.session_state:
        if generate_btn:
            with st.spinner("🧠 Analyzing document with Claude AI..."):
                summary_data = generate_summary(st.session_state["document_text"])
                st.session_state["summary_data"] = summary_data

        if "summary_data" in st.session_state:
            data = st.session_state["summary_data"]
            if data:
                # Executive Summary
                st.markdown("""
                <div class="summary-card">
                    <h3>📌 Executive Summary</h3>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f"> {data.get('executive_summary', 'N/A')}")

                # Stats row
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                    <div class="metric-box">
                        <div class="metric-value" style="font-size:1.2rem;">{data.get('difficulty_level', 'N/A')}</div>
                        <div class="metric-label">Difficulty Level</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""
                    <div class="metric-box">
                        <div class="metric-value" style="font-size:1.2rem;">{data.get('estimated_read_time', 'N/A')}</div>
                        <div class="metric-label">Read Time</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col3:
                    word_count = st.session_state.get("metadata", {}).get("word_count", "N/A")
                    st.markdown(f"""
                    <div class="metric-box">
                        <div class="metric-value" style="font-size:1.2rem;">{word_count:,}</div>
                        <div class="metric-label">Total Words</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # Two column layout for topics and key points
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("""
                    <div class="summary-card">
                        <h3>🗂️ Main Topics</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    topics = data.get("main_topics", [])
                    for i, topic in enumerate(topics, 1):
                        st.markdown(f"""
                        <div style="display:flex; align-items:center; gap:10px; padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.06);">
                            <span style="color:#7c3aed; font-family:'Space Mono',monospace; font-size:0.8rem;">{i:02d}</span>
                            <span style="color:#f0f0ff; font-size:0.9rem;">{topic}</span>
                        </div>
                        """, unsafe_allow_html=True)

                with col2:
                    st.markdown("""
                    <div class="summary-card">
                        <h3>✅ Key Points</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    key_points = data.get("key_points", [])
                    for point in key_points:
                        st.markdown(f"""
                        <div style="display:flex; gap:10px; padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.06);">
                            <span style="color:#00d4ff;">▸</span>
                            <span style="color:#f0f0ff; font-size:0.9rem; line-height:1.5;">{point}</span>
                        </div>
                        """, unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # Important Facts
                facts = data.get("important_facts", [])
                if facts:
                    st.markdown("""
                    <div class="summary-card">
                        <h3>💡 Important Facts</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    cols = st.columns(min(len(facts), 3))
                    for col, fact in zip(cols, facts):
                        with col:
                            st.info(fact)

                # Conclusion
                conclusion = data.get("conclusion", "")
                if conclusion:
                    st.markdown(f"""
                    <div class="summary-card" style="border-color: rgba(0,212,255,0.2); background: rgba(0,212,255,0.04);">
                        <h3>🎯 Conclusion</h3>
                        <p style="color: #f0f0ff; line-height: 1.7; margin:0;">{conclusion}</p>
                    </div>
                    """, unsafe_allow_html=True)

    # Generate Flashcards
    if flashcard_btn or "flashcards" in st.session_state:
        if flashcard_btn:
            with st.spinner("🃏 Creating flashcards..."):
                flashcards = generate_flashcards(st.session_state["document_text"])
                st.session_state["flashcards"] = flashcards

        if "flashcards" in st.session_state and st.session_state["flashcards"]:
            st.markdown("---")
            st.markdown("""
            <div class="page-header">
                <div class="page-title" style="font-size:1.5rem;">🃏 Study Flashcards</div>
            </div>
            """, unsafe_allow_html=True)

            flashcards = st.session_state["flashcards"]

            # Track which cards are flipped
            if "flipped_cards" not in st.session_state:
                st.session_state["flipped_cards"] = set()

            cols = st.columns(2)
            for i, card in enumerate(flashcards):
                with cols[i % 2]:
                    is_flipped = i in st.session_state["flipped_cards"]
                    card_color = "rgba(0,255,135,0.07)" if is_flipped else "rgba(124,58,237,0.07)"
                    border_color = "rgba(0,255,135,0.2)" if is_flipped else "rgba(124,58,237,0.2)"
                    content = card.get("back", "") if is_flipped else card.get("front", "")
                    label = "Answer" if is_flipped else "Question"

                    st.markdown(f"""
                    <div style="background:{card_color}; border: 1px solid {border_color}; border-radius:14px; padding:20px; margin-bottom:12px; min-height:100px;">
                        <div style="font-size:0.7rem; color:#8888aa; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:8px; font-family:'Space Mono',monospace;">Card {i+1} · {label}</div>
                        <div style="color:#f0f0ff; font-size:0.9rem; line-height:1.6;">{content}</div>
                    </div>
                    """, unsafe_allow_html=True)

                    if st.button(f"{'↩️ Hide Answer' if is_flipped else '👁️ Show Answer'}", key=f"flip_{i}"):
                        if is_flipped:
                            st.session_state["flipped_cards"].discard(i)
                        else:
                            st.session_state["flipped_cards"].add(i)
                        st.rerun()
