# 🧠 DocuMind AI — Document & Lecture Intelligence System

[![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red?style=flat-square&logo=streamlit)](https://streamlit.io)
[![Claude API](https://img.shields.io/badge/Claude-3_Haiku-orange?style=flat-square)](https://anthropic.com)
[![LangChain](https://img.shields.io/badge/LangChain-RAG-green?style=flat-square)](https://langchain.com)

> **Upload any PDF, contract, or recorded lecture → AI extracts key info, summarizes it, generates Q&A, and lets you chat with the document**

Built as a resume-ready portfolio project demonstrating real-world AI engineering skills.

---

## ✨ Features

| Feature | Description | Tech Used |
|---------|-------------|-----------|
| 💬 **Chat with Doc** | Ask questions, get answers grounded in your document | Claude API + LangChain RAG + FAISS |
| 📋 **Smart Summary** | Executive summary, key topics, important facts | Claude 3 Haiku |
| ❓ **Quiz Generator** | Auto-generate MCQ quizzes with explanations | Claude API + JSON parsing |
| 🃏 **Flashcards** | Spaced-repetition style study cards | Claude API |
| 🎤 **Voice to Notes** | Record lectures, transcribe & extract notes | Whisper API + Claude |

---

## 🏗️ Architecture

```
User Uploads PDF
      ↓
PyPDF Loader → Text Chunks (RecursiveCharacterTextSplitter)
      ↓
HuggingFace Embeddings (all-MiniLM-L6-v2) → FAISS Vector Index
      ↓
User asks a question
      ↓
Question → Embedding → FAISS similarity search → Top-K chunks retrieved
      ↓
[Retrieved context + question] → Claude 3 Haiku API → Answer
      ↓
Displayed in Streamlit UI
```

---

## 🛠️ Tech Stack

- **Frontend**: Streamlit (Python web framework)
- **AI/LLM**: Anthropic Claude 3 Haiku (fast, cheap, smart)
- **RAG Pipeline**: LangChain + FAISS vector database
- **Embeddings**: HuggingFace `sentence-transformers/all-MiniLM-L6-v2` (FREE, no API key)
- **PDF Processing**: PyPDF + PyMuPDF
- **Speech-to-Text**: OpenAI Whisper API
- **Deployment**: Local / Streamlit Cloud / Hugging Face Spaces

---

## 🚀 Setup & Run Instructions

### Step 1: Clone / Download the project
```bash
# If you have Git:
git clone <your-repo-url>
cd doc_intelligence

# OR just download and extract the ZIP
```

### Step 2: Create a Python virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install all dependencies
```bash
pip install -r requirements.txt
```
> ⚠️ This may take 5-10 minutes as it installs PyTorch + sentence-transformers.

### Step 4: Set up your API keys
```bash
# Copy the example env file
cp .env.example .env

# Open .env in any text editor and fill in your keys:
# ANTHROPIC_API_KEY=sk-ant-...  ← Required (get from console.anthropic.com)
# OPENAI_API_KEY=sk-...         ← Optional (only for Voice feature)
```

### Step 5: Run the app!
```bash
streamlit run app.py
```

🎉 Open your browser to `http://localhost:8501`

---

## 📁 Project Structure

```
doc_intelligence/
├── app.py                      # Main Streamlit entry point + navigation
├── requirements.txt            # All Python dependencies
├── .env.example               # API key template (rename to .env)
├── README.md                  # This file
│
├── pages/
│   ├── home.py                # Upload page + document stats
│   ├── chat.py                # RAG-powered Q&A chat
│   ├── summary.py             # Summary + flashcards
│   ├── quiz.py                # MCQ quiz generator
│   └── voice.py               # Voice transcription + notes
│
├── utils/
│   ├── document_processor.py  # PDF loading, chunking, FAISS setup
│   └── ai_generator.py        # All Claude API calls (summary/quiz/chat)
│
└── assets/
    └── style.css              # Custom dark theme CSS
```

---

## 💡 How to Get Free API Keys

### Groq API (Required - 100% Free)
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up with Google or Email (free)
3. Click **"API Keys"** → **"Create API Key"**
4. Copy and paste into `.env` file as `GROQ_API_KEY=your_key_here`
5. **Free tier**: 1500 requests/day — no credit card needed

> ✅ Groq provides both **LLaMA 3.3 70B** (for Chat, Summary, Quiz) and **Whisper Large V3** (for Voice to Notes) — completely free on one single API key!

---

## ☁️ Deploy to Streamlit Cloud (Free Hosting)

1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Add secrets in Settings → Secrets:
   ```
   ANTHROPIC_API_KEY = "sk-ant-..."
   OPENAI_API_KEY = "sk-..."
   ```
5. Click Deploy! 🚀

---

## 🎯 Resume Description

> **DocuMind AI** — Full-Stack AI Document Intelligence System
> - Built RAG (Retrieval Augmented Generation) pipeline using LangChain + FAISS vector database
> - Integrated Anthropic Claude 3 API for document Q&A, summarization, and quiz generation
> - Implemented speech-to-text pipeline using OpenAI Whisper for lecture transcription
> - Developed responsive dark-theme Streamlit UI with custom CSS styling
> - **Stack**: Python, LangChain, FAISS, Claude API, Whisper API, HuggingFace, Streamlit

---

## 🐛 Troubleshooting

**`ModuleNotFoundError`** → Run `pip install -r requirements.txt` again

**`ANTHROPIC_API_KEY not found`** → Make sure `.env` file exists (not `.env.example`) and key is correct

**Slow first load** → HuggingFace downloads the embedding model (~90MB) on first run. It's cached after.

**`torch` install fails** → Try `pip install torch --index-url https://download.pytorch.org/whl/cpu`

---

## 📄 License

MIT License — Free to use, modify, and include in your portfolio.
