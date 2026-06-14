import streamlit as st
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Page config - MUST be first Streamlit command
st.set_page_config(
    page_title="DocuMind AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

from pages import home, chat, summary, quiz, voice

with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <span class="logo-icon">🧠</span>
        <span class="logo-text">DocuMind AI</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "Navigate",
        ["🏠 Home & Upload", "💬 Chat with Doc", "📋 Summary & Key Points", "❓ Quiz Generator", "🎤 Voice to Notes"],
        label_visibility="collapsed"
    )

    st.markdown("---")

    if "uploaded_file_name" in st.session_state:
        st.markdown(f"""
        <div class="file-indicator">
            <div class="file-dot"></div>
            <div>
                <div class="file-label">Active Document</div>
                <div class="file-name">{st.session_state.uploaded_file_name[:25]}...</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Check API key status
    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key and groq_key != "your_groq_api_key_here":
        st.markdown('<div class="status-pill">✓ Groq API Connected</div>', unsafe_allow_html=True)
    else:
        st.error("⚠️ GROQ_API_KEY missing in .env file")

    st.markdown("""
    <div class="sidebar-footer">
        <div>Groq LLaMA3 + LangChain RAG</div>
        <div>100% Free AI Project</div>
    </div>
    """, unsafe_allow_html=True)

if "🏠 Home & Upload" in page:
    home.render()
elif "💬 Chat with Doc" in page:
    chat.render()
elif "📋 Summary & Key Points" in page:
    summary.render()
elif "❓ Quiz Generator" in page:
    quiz.render()
elif "🎤 Voice to Notes" in page:
    voice.render()
