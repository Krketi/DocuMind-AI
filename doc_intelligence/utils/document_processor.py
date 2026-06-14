"""
utils/document_processor.py
PDF loading, chunking, FAISS vector store - works with Groq
"""

import os
import streamlit as st
from typing import Optional, List
import tempfile
import re

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document


def load_and_process_pdf(uploaded_file) -> Optional[List[Document]]:
    """Load PDF and split into chunks."""
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(uploaded_file.read())
            tmp_path = tmp_file.name

        loader = PyPDFLoader(tmp_path)
        pages = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )
        chunks = splitter.split_documents(pages)
        os.unlink(tmp_path)
        return chunks

    except Exception as e:
        st.error(f"Error processing PDF: {str(e)}")
        return None


def create_vector_store(chunks: List[Document]):
    """Create FAISS vector store using free HuggingFace embeddings."""
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"}
        )
        vectorstore = FAISS.from_documents(chunks, embeddings)
        return vectorstore
    except Exception as e:
        st.error(f"Error creating vector store: {str(e)}")
        return None


def get_relevant_context(vectorstore, question: str, k: int = 4) -> str:
    """Retrieve top-k relevant chunks for a question."""
    try:
        docs = vectorstore.similarity_search(question, k=k)
        return "\n\n".join([doc.page_content for doc in docs])
    except Exception as e:
        return ""


def get_document_text(chunks: List[Document], max_chars: int = 12000) -> str:
    """Get combined text from chunks."""
    full_text = " ".join([c.page_content for c in chunks])
    return full_text[:max_chars]


def count_words(text: str) -> int:
    return len(re.findall(r'\b\w+\b', text))


def extract_metadata(chunks: List[Document]) -> dict:
    total_text = " ".join([c.page_content for c in chunks])
    pages = set()
    for chunk in chunks:
        if "page" in chunk.metadata:
            pages.add(chunk.metadata["page"])
    return {
        "total_chunks": len(chunks),
        "total_pages": len(pages) if pages else "N/A",
        "word_count": count_words(total_text),
        "char_count": len(total_text)
    }
