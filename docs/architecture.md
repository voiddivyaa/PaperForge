# PaperForge - Architecture & Technical Documentation

## Overview
PaperForge is an AI-powered Research Intelligence Platform built as a single-page Streamlit application. It is designed to take static research papers (PDFs) and transform them into an interactive research journey. 

The application follows an **MVP (Minimum Viable Product) Architecture** tailored for data science workflows, focusing on structured data extraction, local AI inferencing, and semantic literature search.

---

## Technical Stack
- **Frontend & UI:** Streamlit (Python-based monolithic UI framework)
- **PDF Processing:** PyMuPDF (Text extraction), LangChain (Text chunking)
- **AI & LLM:** Qwen3.5 (via local Ollama Server)
- **Database:** PostgreSQL with `pgvector` (via NeonDB or Local)
- **Literature Retrieval:** Semantic Scholar API (with OpenAlex fallback) + Hybrid Search (BM25 + SPECTER2 via SentenceTransformers)
- **Language:** Python 3

---

## System Architecture

The architecture is built around a sequential pipeline processing the PDF, analyzing it via AI, storing embeddings, and supporting retrieval.

```text
┌───────────────┐
│  PDF Upload   │ (Streamlit Interface)
└───────┬───────┘
        ↓
┌───────────────┐
│ PDF Processor │ (PyMuPDF - Raw Text Extraction & Section Detection)
│   & Chunker   │ (LangChain - Recursive Character Splitting)
└───────┬───────┘
        ↓
┌───────────────┐
│ Ollama (Qwen) │ (Local LLM Execution via HTTP API)
│  Extraction   │ (Strict JSON Output Formatting)
└───────┬───────┘
        ↓
┌─────────────────────┐
│ Structured Research │ (JSON: Problem, Methodology, Results, etc.)
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│    PostgreSQL &     │ (Stores metadata in standard relational tables)
│      pgvector       │ (Stores chunk embeddings in vector dimensions)
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│Literature Retrieval │ (Semantic Scholar API)
│  (Hybrid Search)    │ (Ranks using BM25 Lexical + SPECTER2 Semantic)
└─────────────────────┘
```

---

## Module Explanations (How it Works)

### 1. `app.py` (The Core Engine)
This is the main entry point of the application. Since it uses Streamlit, there is no separate frontend React code or backend Node.js code. The Python script runs top-to-bottom, rendering the user interface, handling file uploads, orchestrating function calls to the modules below, and reacting to user inputs.

### 2. `modules/pdf_parser.py` (Processing Layer)
Handles the conversion of raw PDFs into machine-readable text.
- Uses **PyMuPDF (`fitz`)** to read the PDF stream.
- Detects standard academic sections (Abstract, Introduction, etc.) using Regular Expressions.
- Chunks the resulting text into smaller segments using **LangChain's `RecursiveCharacterTextSplitter`** to prepare the text for Vector Database storage.

### 3. `modules/analyzer.py` (AI Extraction Layer)
Handles the intelligence of the application using Local LLMs.
- Connects to a local **Ollama** server running the **Qwen** model (defaulting to `qwen3.5:latest`).
- Injects the paper text into highly structured prompts (found in `prompts.py`).
- Enforces Ollama to output valid JSON (`format="json"`) containing the research problem, methodology, experiments, results, and limitations.

### 4. `modules/database.py` (Storage Layer)
Manages the dual-purpose PostgreSQL database.
- Connects to **NeonDB** (or a local Postgres instance) via the `DATABASE_URL` environment variable.
- Uses `psycopg2` and `pgvector` to interact with the database.
- **`papers` table:** Stores standard relational data (the filename and the structured JSON output from Qwen).
- **`document_chunks` table:** Stores text chunks and their 768-dimensional SPECTER2 vector embeddings natively in Postgres using the `vector` data type.

### 5. `modules/literature.py` (Retrieval Layer)
Empowers the "Research Evolution" feature to find related papers.
- Queries the **Semantic Scholar Graph API** to fetch paper metadata, with an automatic fallback to the **OpenAlex API** if rate limits (HTTP 429) are encountered.
- Ranks the returned papers using a **Hybrid Search** approach:
  - **BM25 Lexical Search:** Matches exact keyword overlap.
  - **SPECTER2 Semantic Search:** Uses `sentence-transformers` (`allenai/specter2_base`) to generate mathematical representations of the queries and abstracts to find conceptual similarities.
  - Normalizes and combines both scores to present the most relevant literature.

### 6. `modules/static_metrices.py`
A lightweight, regex-driven module that scans the paper to count basic statistics such as pages, words, figures, tables, and citations without needing heavy AI processing.
