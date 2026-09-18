# PaperForge - Architecture & Technical Documentation

## Overview
PaperForge is an AI-powered Research Intelligence Platform built as a single-page Streamlit application. It is designed to take static research papers (PDFs) and transform them into an interactive research journey. 

The application follows an **MVP (Minimum Viable Product) Architecture** tailored for data science workflows, focusing on structured data extraction, local AI inferencing, and semantic literature search.

---

## Technical Stack
- **Frontend & UI:** Streamlit (Python-based monolithic UI framework)
- **PDF Processing:** PyMuPDF (Text extraction + First-page thumbnail generation), LangChain (Text chunking)
- **AI & LLM:** Dual-mode — Local Ollama (Qwen3.5) **or** Cloud Google Gemini (toggled via `USE_CLOUD_LLM` in `.env`)
- **Database:** PostgreSQL with `pgvector` (via NeonDB or Local)
- **Literature Retrieval:** Semantic Scholar API (with OpenAlex fallback) + Hybrid Search (BM25 + SPECTER2 via SentenceTransformers)
- **Language:** Python 3

---

## System Architecture

The architecture is built around a sequential pipeline processing the PDF, analyzing it via AI, storing embeddings, and supporting retrieval.

```text
┌─────────────────────┐
│  Multi-PDF Upload   │ (Streamlit Interface — accept_multiple_files)
└─────────┬───────────┘
          ↓
┌─────────────────────┐
│  Visual Paper Cards │ (PyMuPDF Thumbnails + Per-Paper State Isolation)
└─────────┬───────────┘
          ↓
┌─────────────────────┐
│   PDF Processor     │ (PyMuPDF - Raw Text Extraction & Section Detection)
│     & Chunker       │ (LangChain - Recursive Character Splitting)
└─────────┬───────────┘
          ↓
┌─────────────────────┐
│    LLM Router       │ (ask_llm → Ollama/Qwen OR Google Gemini)
│    Extraction       │ (Strict JSON Output Formatting)
└─────────┬───────────┘
          ↓
┌─────────────────────┐
│ Structured Research │ (JSON: Problem, Methodology, Results, etc.)
└─────────┬───────────┘
          ↓
┌─────────────────────┐
│    PostgreSQL &     │ (Stores metadata in standard relational tables)
│      pgvector       │ (Stores chunk embeddings in vector dimensions)
└─────────┬───────────┘
          ↓
┌─────────────────────────────────────────────────┐
│  Literature Retrieval    │  Novelty Checker     │
│  (Semantic Scholar API)  │  (RAG: pgvector +    │
│  (BM25 + SPECTER2)       │   LLM Validation)    │
└──────────────────────────┴──────────────────────┘
```

---

## Module Explanations (How it Works)

### 1. `app.py` (The Core Engine)
This is the main entry point of the application. Since it uses Streamlit, there is no separate frontend or backend code. Key responsibilities:
- **Multi-Paper Upload:** Accepts multiple PDFs simultaneously via `accept_multiple_files=True`.
- **Visual Paper Cards:** For each uploaded paper, generates a first-page thumbnail using PyMuPDF and renders it in a horizontal card layout using `st.columns`. Each card shows the thumbnail, filename, processing status (✅/⏳), and a "Select" button.
- **Per-Paper State Isolation:** Uses `st.session_state.paper_states` (a dictionary keyed by filename) to store each paper's metrics, chunks, analysis results, and database ID independently. Switching between papers instantly loads the correct data without re-processing.
- **Idempotent Processing:** The "Extract Structured Data" button is automatically disabled for papers that have already been processed.

### 2. `modules/pdf_parser.py` (Processing Layer)
Handles the conversion of raw PDFs into machine-readable text and visual thumbnails.
- Uses **PyMuPDF (`fitz`)** to read the PDF stream.
- Generates a **thumbnail image** of the first page using `fitz.get_pixmap()` for the Visual Paper Cards UI.
- Detects standard academic sections (Abstract, Introduction, etc.) using Regular Expressions.
- Chunks the resulting text into smaller segments using **LangChain's `RecursiveCharacterTextSplitter`** to prepare the text for Vector Database storage.

### 3. `modules/analyzer.py` (AI Extraction Layer)
Handles the intelligence of the application using a configurable LLM backend.
- **Dual-Mode LLM Router (`ask_llm`):** Reads the `USE_CLOUD_LLM` environment variable. If `true`, routes all prompts to **Google Gemini** (with automatic model fallback through a list of Gemini models). If `false`, routes to the local **Ollama** server running **Qwen3.5**.
- Injects the paper text into highly structured prompts (found in `prompts.py`).
- Includes robust JSON parsing with regex fallback for malformed model output.
- **Novelty Validation (`validate_novelty`):** Takes a user's proposed research idea and retrieved paper chunks, injects them into a peer-review prompt, and returns an analysis of whether the idea already exists in the literature.

### 4. `modules/database.py` (Storage Layer)
Manages the dual-purpose PostgreSQL database.
- Connects to **NeonDB** (or a local Postgres instance) via the `DATABASE_URL` environment variable.
- Uses `psycopg2` and `pgvector` to interact with the database.
- **`papers` table:** Stores standard relational data (the filename and the structured JSON output from the LLM).
- **`document_chunks` table:** Stores text chunks and their 768-dimensional SPECTER2 vector embeddings natively in Postgres using the `vector` data type.
- **`query_similar_chunks`:** Performs cosine similarity search (`<->` operator with explicit `::vector` cast) against stored embeddings. Supports optional `paper_ids` filtering to restrict search to specific session papers (used by Novelty Checker).

### 5. `modules/literature.py` (Retrieval Layer)
Empowers the "Research Evolution" feature to find related papers.
- Queries the **Semantic Scholar Graph API** to fetch paper metadata, with an automatic fallback to the **OpenAlex API** if rate limits (HTTP 429) are encountered.
- Ranks the returned papers using a **Hybrid Search** approach:
  - **BM25 Lexical Search:** Matches exact keyword overlap.
  - **SPECTER2 Semantic Search:** Uses `sentence-transformers` (`allenai/specter2_base`) to generate mathematical representations of the queries and abstracts to find conceptual similarities.
  - Normalizes and combines both scores to present the most relevant literature.

### 6. `modules/static_metrices.py`
A lightweight, regex-driven module that scans the paper to count basic statistics such as pages, words, figures, tables, and citations without needing heavy AI processing.

### 7. `modules/prompts.py` (Prompt Templates)
Contains all LLM prompt templates used by the analyzer:
- **`STRUCTURED_EXTRACTION_PROMPT`:** Instructs the LLM to extract problem, methodology, experiments, results, and limitations as strict JSON.
- **`QA_PROMPT`:** For the "Ask the Paper" feature — answers user questions using only the paper context.
- **`NOVELTY_PROMPT`:** For the Novelty Checker — instructs the LLM to act as an expert peer reviewer, compare the user's proposed idea against retrieved paper excerpts, and identify overlaps or gaps.
