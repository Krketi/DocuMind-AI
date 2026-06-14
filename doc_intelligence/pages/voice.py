"""
pages/voice.py - Voice/audio transcription and note-taking with Whisper
"""

import streamlit as st
from utils.ai_generator import transcribe_audio_whisper, process_voice_notes
import os


def render():
    st.markdown("""
    <div class="page-header">
        <div class="page-title">🎤 Voice to Notes</div>
        <div class="page-subtitle">Upload lecture recordings → Auto-transcribe with Whisper → Extract structured notes</div>
    </div>
    """, unsafe_allow_html=True)

    # Check for OpenAI key
    has_openai = bool(os.getenv("OPENAI_API_KEY"))

    if not has_openai:
        st.warning("""
        ⚠️ **OpenAI API key not found.** Voice transcription uses Whisper API (OpenAI).
        
        To enable this feature:
        1. Get a free API key at [platform.openai.com](https://platform.openai.com)
        2. Add `OPENAI_API_KEY=your_key` to your `.env` file
        3. Restart the app
        
        **You can still test with manual text input below ↓**
        """)

    # Tabs for different input methods
    tab1, tab2 = st.tabs(["🎤 Upload Audio/Video", "✍️ Paste Text (Manual)"])

    with tab1:
        st.markdown("""
        <div class="summary-card">
            <h3>Supported Formats</h3>
            <p style="color:#8888aa; font-size:0.88rem;">MP3, MP4, M4A, WAV, WEBM, OGG (Max 25MB)</p>
        </div>
        """, unsafe_allow_html=True)

        audio_file = st.file_uploader(
            "Upload audio or video file",
            type=["mp3", "mp4", "m4a", "wav", "webm", "ogg"],
            label_visibility="collapsed"
        )

        if audio_file is not None:
            st.audio(audio_file)

            col1, col2 = st.columns([2, 1])
            with col1:
                transcribe_btn = st.button("🎙️ Transcribe with Whisper AI", use_container_width=True)

            if transcribe_btn:
                if not has_openai:
                    st.error("Please add your OPENAI_API_KEY to .env file first.")
                else:
                    with st.spinner("🎙️ Transcribing with OpenAI Whisper..."):
                        transcript = transcribe_audio_whisper(audio_file)

                    if transcript.startswith("ERROR"):
                        st.error(transcript)
                    else:
                        st.session_state["voice_transcript"] = transcript
                        with st.spinner("📝 Processing notes with Claude AI..."):
                            notes = process_voice_notes(transcript)
                            st.session_state["voice_notes"] = notes
                        st.success("✅ Transcription complete!")
                        st.rerun()

    with tab2:
        st.markdown("**Paste your lecture notes or transcript manually:**")
        manual_text = st.text_area(
            "Paste text here...",
            placeholder="Paste lecture notes, meeting transcript, or any text you want to analyze...",
            height=200,
            label_visibility="collapsed"
        )

        if st.button("📝 Process Notes with AI", use_container_width=False):
            if manual_text.strip():
                st.session_state["voice_transcript"] = manual_text
                with st.spinner("🤖 Processing with Claude AI..."):
                    notes = process_voice_notes(manual_text)
                    st.session_state["voice_notes"] = notes
                st.success("✅ Notes processed!")
                st.rerun()
            else:
                st.warning("Please paste some text first.")

    # Display results
    if "voice_notes" in st.session_state and st.session_state["voice_notes"]:
        st.markdown("---")
        notes = st.session_state["voice_notes"]

        # Header with title
        st.markdown(f"""
        <div style="background:rgba(0,212,255,0.07); border:1px solid rgba(0,212,255,0.2); 
             border-radius:14px; padding:20px; margin: 20px 0;">
            <div style="font-family:'Space Mono',monospace; font-size:0.7rem; color:#00d4ff; 
                 text-transform:uppercase; letter-spacing:0.1em; margin-bottom:8px;">Generated Notes</div>
            <div style="font-family:'Syne',sans-serif; font-size:1.4rem; font-weight:700; color:#f0f0ff;">
                {notes.get('title', 'Voice Notes')}
            </div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            # Summary
            st.markdown("""
            <div class="summary-card"><h3>📝 Summary</h3></div>
            """, unsafe_allow_html=True)
            st.markdown(f"> {notes.get('summary', 'N/A')}")

            st.markdown("<br>", unsafe_allow_html=True)

            # Key Points
            key_points = notes.get("key_points", [])
            if key_points:
                st.markdown("""
                <div class="summary-card"><h3>✅ Key Points</h3></div>
                """, unsafe_allow_html=True)
                for point in key_points:
                    st.markdown(f"""
                    <div style="display:flex; gap:10px; padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.06);">
                        <span style="color:#00d4ff;">▸</span>
                        <span style="color:#f0f0ff; font-size:0.9rem;">{point}</span>
                    </div>
                    """, unsafe_allow_html=True)

        with col2:
            # Action Items
            action_items = notes.get("action_items", [])
            if action_items:
                st.markdown("""
                <div class="summary-card"><h3>✔️ Action Items</h3></div>
                """, unsafe_allow_html=True)
                for item in action_items:
                    st.markdown(f"""
                    <div style="display:flex; gap:10px; padding: 8px 0;">
                        <span style="color:#00ff87;">□</span>
                        <span style="color:#f0f0ff; font-size:0.9rem;">{item}</span>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Important Terms
            terms = notes.get("important_terms", [])
            if terms:
                st.markdown("""
                <div class="summary-card"><h3>🔤 Important Terms</h3></div>
                """, unsafe_allow_html=True)
                terms_html = "".join([
                    f'<span class="tech-tag">{t}</span>' for t in terms
                ])
                st.markdown(terms_html, unsafe_allow_html=True)

        # Full transcript
        with st.expander("📜 View Full Transcript"):
            st.text_area(
                "Transcript",
                value=notes.get("cleaned_transcript", st.session_state.get("voice_transcript", "")),
                height=300,
                label_visibility="collapsed"
            )

        # Download notes
        st.markdown("<br>", unsafe_allow_html=True)
        notes_text = f"""# {notes.get('title', 'Voice Notes')}

## Summary
{notes.get('summary', '')}

## Key Points
{chr(10).join(['- ' + p for p in notes.get('key_points', [])])}

## Action Items
{chr(10).join(['- [ ] ' + a for a in notes.get('action_items', [])])}

## Important Terms
{', '.join(notes.get('important_terms', []))}

## Full Transcript
{notes.get('cleaned_transcript', '')}
"""
        st.download_button(
            "📥 Download Notes as Markdown",
            data=notes_text,
            file_name="lecture_notes.md",
            mime="text/markdown"
        )

        if st.button("🗑️ Clear Notes"):
            for key in ["voice_notes", "voice_transcript"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
