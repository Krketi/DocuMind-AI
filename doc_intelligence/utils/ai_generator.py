"""
utils/ai_generator.py
All AI generation using Groq FREE API - Summary, Quiz, Chat, Voice Notes
"""

import os
import json
import re
from groq import Groq


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found. Please add it to your .env file.")
    return Groq(api_key=api_key)


def call_groq(prompt: str, max_tokens: int = 1500, temperature: float = 0.3) -> str:
    """Single reusable function to call Groq API."""
    client = get_groq_client()
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",  # Free, fast model on Groq
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
        temperature=temperature
    )
    return response.choices[0].message.content.strip()


def parse_json_response(text: str):
    """Safely parse JSON from LLM response."""
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'^```\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    text = text.strip()
    return json.loads(text)


def generate_summary(document_text: str) -> dict:
    """Generate structured summary with key points, topics, facts."""
    prompt = f"""Analyze this document and return a JSON object with exactly these keys:
{{
    "executive_summary": "3-4 sentence overview of the entire document",
    "main_topics": ["topic 1", "topic 2", "topic 3", "topic 4", "topic 5"],
    "key_points": ["key point 1", "key point 2", "key point 3", "key point 4", "key point 5"],
    "important_facts": ["fact 1", "fact 2", "fact 3"],
    "conclusion": "Main conclusion or purpose of this document in 1-2 sentences",
    "difficulty_level": "Beginner or Intermediate or Advanced",
    "estimated_read_time": "X minutes"
}}

Document:
{document_text[:6000]}

Return ONLY the JSON object. No extra text."""

    try:
        text = call_groq(prompt, max_tokens=1500)
        return parse_json_response(text)
    except json.JSONDecodeError:
        return {
            "executive_summary": text[:500] if 'text' in dir() else "Could not parse summary.",
            "main_topics": [],
            "key_points": [],
            "important_facts": [],
            "conclusion": "",
            "difficulty_level": "N/A",
            "estimated_read_time": "N/A"
        }
    except Exception as e:
        return {"executive_summary": f"Error: {str(e)}", "main_topics": [], "key_points": [],
                "important_facts": [], "conclusion": "", "difficulty_level": "N/A", "estimated_read_time": "N/A"}


def generate_quiz(document_text: str, num_questions: int = 5, difficulty: str = "Medium") -> list:
    """Generate multiple choice quiz questions."""
    prompt = f"""Create {num_questions} multiple choice quiz questions from this document.
Difficulty: {difficulty}

Return ONLY a JSON array like this:
[
    {{
        "question": "Question text?",
        "options": ["A) Option one", "B) Option two", "C) Option three", "D) Option four"],
        "correct_answer": "A) Option one",
        "explanation": "Why this is correct in one sentence"
    }}
]

Document:
{document_text[:5000]}

Return ONLY the JSON array."""

    try:
        text = call_groq(prompt, max_tokens=2000)
        return parse_json_response(text)
    except Exception as e:
        return []


def generate_flashcards(document_text: str, num_cards: int = 8) -> list:
    """Generate study flashcards."""
    prompt = f"""Create {num_cards} study flashcards from this document.

Return ONLY a JSON array:
[
    {{
        "front": "Question or term",
        "back": "Answer or definition in 1-2 sentences"
    }}
]

Document:
{document_text[:5000]}

Return ONLY the JSON array."""

    try:
        text = call_groq(prompt, max_tokens=1500)
        return parse_json_response(text)
    except Exception as e:
        return []


def chat_with_document(question: str, context_text: str, chat_history: list = None) -> str:
    """Chat with document using context."""
    history_text = ""
    if chat_history:
        for msg in chat_history[-4:]:
            role = "User" if msg["role"] == "user" else "Assistant"
            history_text += f"{role}: {msg['content']}\n"

    prompt = f"""You are a helpful document assistant. Answer the question based ONLY on the document context below.
If the answer is not in the document, say "I couldn't find that in the document."
Be clear, accurate, and concise.

Document Context:
{context_text[:5000]}

Previous Conversation:
{history_text}

Question: {question}

Answer:"""

    try:
        return call_groq(prompt, max_tokens=1024, temperature=0.3)
    except Exception as e:
        return f"Error: {str(e)}"


def process_voice_notes(transcript: str) -> dict:
    """Process voice transcript into structured notes."""
    prompt = f"""Convert this transcript into structured notes.

Return ONLY a JSON object:
{{
    "title": "Short title for these notes",
    "summary": "2-3 sentence summary",
    "key_points": ["point 1", "point 2", "point 3", "point 4", "point 5"],
    "action_items": ["action 1", "action 2"],
    "important_terms": ["term 1", "term 2", "term 3"],
    "cleaned_transcript": "Cleaned version of the transcript"
}}

Transcript:
{transcript[:4000]}

Return ONLY the JSON."""

    try:
        text = call_groq(prompt, max_tokens=1500)
        return parse_json_response(text)
    except Exception as e:
        return {
            "title": "Voice Notes",
            "summary": transcript[:200],
            "key_points": [],
            "action_items": [],
            "important_terms": [],
            "cleaned_transcript": transcript
        }


def transcribe_audio_whisper(audio_file) -> str:
    """Transcribe audio using Groq's free Whisper endpoint."""
    try:
        client = get_groq_client()
        transcription = client.audio.transcriptions.create(
            file=(audio_file.name, audio_file.read(), audio_file.type),
            model="whisper-large-v3",  # Free on Groq!
        )
        return transcription.text
    except Exception as e:
        return f"ERROR: {str(e)}"
