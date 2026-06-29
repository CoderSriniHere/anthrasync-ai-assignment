# Enterprise Knowledge Assistant

A production-oriented, fully local Retrieval-Augmented Generation (RAG) system built to securely ingest enterprise documents and answer natural language queries with complete source citations.

## 🛠️ Technology Stack & Design Decisions
- **Orchestration:** LangChain (Robust pipeline building and retrieval chain management).
- **Vector Database:** ChromaDB (Persistent local vector storage; requires zero cloud overhead and ensures complete data privacy).
- **Embedding Model:** HuggingFace `all-MiniLM-L6-v2` (A lightweight, 90MB local model optimized for semantic text matching).
- **LLM Engine:** Ollama running `Llama3` (Executes advanced reasoning completely on-premise, preventing any external data leaks).
- **UI Interface:** Streamlit (Provides a clean, intuitive, conversational interface for business users).

## 📊 System Architecture & Ingestion Pipeline
1. **Data Ingestion:** Documents are parsed using `PyPDFDirectoryLoader`, which extracts text and auto-tags metadata (`source` and `page`).
2. **Chunking Strategy:** Text is broken down using a `RecursiveCharacterTextSplitter` (Chunk Size: 1000, Overlap: 150) to retain paragraphs and prevent context fragmentation across boundaries.
3. **Retrieval & Prompt Engineering:** Queries undergo a semantic vector search. The top-k matches are fed into a strictly controlled system prompt designed to prevent hallucinations by explicitly mandating an "I don't know" response if the information falls outside the provided context.

## 🚀 Setup & Execution Instructions

### Prerequisites
Ensure you have **Python 3.10+** and **Ollama** installed on your system.

### 1. Environment Setup
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
pip install -r requirements.txt