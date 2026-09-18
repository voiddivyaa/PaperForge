# PaperForge: Implemented Features & Technology

Here is the concise breakdown of the features currently live in the PaperForge application and the exact technologies powering them.

### 1. Interactive UI Dashboard
- **Feature:** A single-page web interface to upload papers, navigate tabs, and view results.
- **Technology:** **Streamlit** (Python web framework).

### 2. Multi-Paper Upload & Visual Paper Cards
- **Feature:** Upload multiple research papers at once. Each paper is displayed as a visual card showing a thumbnail of its first page, filename, and processing status (✅/⏳). Click a card to switch the active paper across all tabs.
- **Technology:** **Streamlit** (`accept_multiple_files`, `st.columns`), **PyMuPDF (`fitz`)** for first-page thumbnail generation via `get_pixmap()`.

### 3. PDF Parsing & Chunking
- **Feature:** Extracts raw text from uploaded PDFs and slices it into overlapping segments so the AI doesn't lose context.
- **Technology:** **PyMuPDF (`fitz`)** for text extraction, **Langchain (`RecursiveCharacterTextSplitter`)** for chunking.

### 4. Static Paper Metrics
- **Feature:** Instantly counts pages, words, citations, and sections to display a "Paper at a Glance" summary.
- **Technology:** **Python Regular Expressions (`re`)** for high-speed offline scanning.

### 5. Intelligent Data Extraction & Gap Detection
- **Feature:** Reads the paper and outputs highly structured data (Problem, Methodology, Results, Limitations). Automatically disables re-extraction for already processed papers.
- **Technology:** **Dual-mode LLM** — toggleable between local **Ollama (Qwen 3.5)** and cloud **Google Gemini** via `USE_CLOUD_LLM` in `.env`.

### 6. Per-Paper State Isolation
- **Feature:** Each uploaded paper's analysis, metrics, and database ID are stored independently. Switching between papers instantly loads the correct data without re-processing or data loss.
- **Technology:** **Streamlit `session_state`** (dictionary keyed by filename).

### 7. Vector Database (Memory)
- **Feature:** Permanently saves the extracted chunks and their mathematical representations so the app can remember uploaded papers.
- **Technology:** **PostgreSQL** database utilizing the **`pgvector`** extension.

### 8. Literature Search (Research Evolution)
- **Feature:** Finds related papers on the internet and mathematically ranks which ones are most relevant to your uploaded paper.
- **Technology:** **Semantic Scholar API** (with **OpenAlex API** fallback). Uses **Hybrid Search** combining exact keyword matching (`rank_bm25`) with deep semantic meaning using `sentence-transformers` (**`allenai/specter2_base`**).

### 9. Ask The Paper (Q&A)
- **Feature:** Allows users to ask custom questions about the uploaded paper and get instant answers.
- **Technology:** **Context-Augmented Generation (Prompt Stuffing)** using the active LLM (Ollama or Gemini).

### 10. Novelty Checker & Idea Validation
- **Feature:** Users propose a research idea in free text. The app converts the idea into a vector embedding, searches the database for the most similar chunks from *only the papers selected via checkboxes*, and sends them to the LLM to determine if the methodology already exists.
- **Technology:** **RAG (Retrieval-Augmented Generation)** — `pgvector` cosine similarity search (`<->` operator) + LLM peer-review prompt. Uses **SPECTER2** for idea embedding and session-scoped `paper_ids` filtering.
