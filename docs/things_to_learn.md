# PaperForge: Architecture — Things to Learn

This guide is for the PaperForge team. It maps every technology and concept used in PaperForge to what you should study to understand **why** we used it and **how** it works under the hood.

> **Tip:** You don't need to master everything at once. Start with the sections marked ⭐ (Core) first, then move to 🔶 (Intermediate), and finally 🔷 (Advanced).

---

## ⭐ 1. Python & Virtual Environments (Core)

**Where we use it:** The entire project is written in Python.

**What to study:**
- Python 3.10+ features (f-strings, type hints, `match` statements).
- What a **virtual environment** (`venv`) is and why we don't install packages globally.
- How `pip install -r requirements.txt` works.
- The `os` and `dotenv` modules — how `.env` files load secrets into `os.getenv()`.

**Resources:**
- [Real Python — Virtual Environments](https://realpython.com/python-virtual-environments-a-primer/)
- [Python `dotenv` docs](https://pypi.org/project/python-dotenv/)

---

## ⭐ 2. Streamlit (Core)

**Where we use it:** `app.py` — the entire frontend and backend in one file.

**What to study:**
- How Streamlit re-runs the entire Python script top-to-bottom on every user interaction.
- Key widgets: `st.file_uploader`, `st.button`, `st.tabs`, `st.columns`, `st.metric`, `st.spinner`.
- **`st.session_state`** — this is critical. It's how we persist data (like `paper_states`) across reruns without losing it. Understand it deeply.
- How `st.cache_resource` prevents expensive operations (like DB init) from running on every rerun.
- CSS injection via `st.markdown(unsafe_allow_html=True)`.

**Resources:**
- [Streamlit Official Docs](https://docs.streamlit.io/)
- [Session State Guide](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state)
- [Streamlit Cheat Sheet](https://docs.streamlit.io/develop/quick-reference/cheat-sheet)

---

## ⭐ 3. PDF Processing with PyMuPDF (Core)

**Where we use it:** `modules/pdf_parser.py`

**What to study:**
- What **PyMuPDF (`fitz`)** is — a Python library to read, render, and manipulate PDF files.
- `fitz.open()` — opening a PDF from a byte stream.
- `page.get_text("text")` — extracting raw text from a page.
- `page.get_pixmap()` — rendering a page as an image (we use this for thumbnails).
- The difference between **text extraction** (getting words) and **OCR** (reading scanned images — we don't do this yet).

**Resources:**
- [PyMuPDF Documentation](https://pymupdf.readthedocs.io/en/latest/)

---

## ⭐ 4. Regular Expressions (Core)

**Where we use it:** `modules/static_metrices.py`, `modules/pdf_parser.py`

**What to study:**
- The `re` module in Python.
- Common patterns: `\d+` (digits), `\b` (word boundary), `(?i)` (case-insensitive).
- How we detect academic sections like "Abstract", "Introduction", "Methodology" using regex.
- How we count figures (`Fig.`, `Figure`), tables, citations, and equations.

**Resources:**
- [RegexOne — Interactive Tutorial](https://regexone.com/)
- [Python `re` docs](https://docs.python.org/3/library/re.html)
- [regex101.com](https://regex101.com/) — test your patterns live.

---

## 🔶 5. Text Chunking with LangChain (Intermediate)

**Where we use it:** `modules/pdf_parser.py` — `get_chunks()`

**What to study:**
- **Why chunking?** LLMs and embedding models have a maximum input size (called a "context window"). A 20-page paper won't fit in one go. So we split it into smaller, overlapping pieces called "chunks".
- `RecursiveCharacterTextSplitter` — LangChain's smart splitter that tries to break text at natural boundaries (`\n\n` → `\n` → ` ` → character level).
- **`chunk_size`** (1000 characters) — how big each chunk is.
- **`chunk_overlap`** (200 characters) — how much text is shared between adjacent chunks so we don't lose context at the boundaries.

**Resources:**
- [LangChain Text Splitters Docs](https://python.langchain.com/docs/concepts/text_splitters/)
- [Chunking Strategies Explained (Blog)](https://www.pinecone.io/learn/chunking-strategies/)

---

## 🔶 6. Large Language Models (LLMs) — Ollama & Gemini (Intermediate)

**Where we use it:** `modules/analyzer.py`

**What to study:**
- **What is an LLM?** A neural network trained on massive text data that can generate human-like text. Examples: GPT, Gemini, Qwen, LLaMA.
- **Ollama** — a tool that lets you run open-source LLMs locally on your laptop. No internet needed, no API key needed. We use `qwen3.5:latest`.
- **Google Gemini** — Google's cloud LLM accessed via API. Needs an API key, but is much faster and doesn't need GPU power on your machine.
- **Prompt Engineering** — The art of writing instructions (prompts) that force the LLM to return structured output. See `modules/prompts.py` for our templates.
- **JSON Output Parsing** — How we extract structured data from the LLM's freeform text response using `json.loads()` and regex fallbacks.
- **The `ask_llm` router pattern** — a single function that reads `USE_CLOUD_LLM` and decides whether to call Ollama or Gemini. This is a simple **Strategy Pattern**.

**Resources:**
- [Ollama Official Site](https://ollama.com/)
- [Google Gemini API Docs](https://ai.google.dev/gemini-api/docs)
- [Prompt Engineering Guide](https://www.promptingguide.ai/)

---

## 🔶 7. Vector Embeddings & Semantic Search (Intermediate)

**Where we use it:** `modules/literature.py`, `modules/database.py`

**This is the most important concept to understand in the entire project.**

**What to study:**
- **What is an embedding?** It's a list of numbers (a vector, e.g., `[0.12, -0.45, 0.78, ...]`) that mathematically represents the *meaning* of a piece of text. Two sentences with similar meanings will have vectors that are close together in space.
- **SPECTER2 (`allenai/specter2_base`)** — the specific model we use. It's trained on academic papers, so it understands research language better than general models.
- The **768 dimensions** — our embeddings are lists of 768 numbers. Each number captures one aspect of meaning.
- **Cosine Similarity / L2 Distance (`<->`)** — mathematical formulas to measure "how close" two vectors are. This is how we find "similar" chunks.
- **Why this matters for Novelty Checking:** When a user types their research idea, we convert it to a vector and find the closest matching paper chunks in the database. If they're very close, the idea might already exist.

**Resources:**
- [What Are Embeddings? (Vicki Boykis)](https://vickiboykis.com/what_are_embeddings/)
- [Sentence Transformers Docs](https://www.sbert.net/)
- [SPECTER2 Paper](https://arxiv.org/abs/2401.04227)

---

## 🔶 8. PostgreSQL & pgvector (Intermediate)

**Where we use it:** `modules/database.py`

**What to study:**
- **PostgreSQL** — a powerful relational database. We use it to store paper metadata and text chunks.
- **SQL basics** — `CREATE TABLE`, `INSERT INTO`, `SELECT`, `ORDER BY`, `LIMIT`.
- **`pgvector`** — an extension for PostgreSQL that adds a native `vector` data type. Instead of just storing text and numbers, we can store embedding vectors directly in the database and run similarity searches using SQL.
- **The `<->` operator** — pgvector's L2 distance operator. `ORDER BY embedding <-> query_vector` sorts rows by similarity.
- **Type Casting (`::vector`)** — PostgreSQL needs explicit type hints. We must cast our Python list to a `::vector` string, or the query crashes.
- **`psycopg2`** — the Python library that connects to PostgreSQL and executes SQL queries.

**Resources:**
- [PostgreSQL Tutorial](https://www.postgresqltutorial.com/)
- [pgvector GitHub](https://github.com/pgvector/pgvector)
- [psycopg2 Docs](https://www.psycopg.org/docs/)

---

## 🔷 9. Hybrid Search: BM25 + Semantic (Advanced)

**Where we use it:** `modules/literature.py` — `search_papers()`

**What to study:**
- **BM25 (Best Matching 25)** — a classic information retrieval algorithm that ranks documents by keyword overlap. If your query says "anomaly detection" and a paper's abstract also says "anomaly detection", BM25 gives it a high score. It's fast but doesn't understand synonyms.
- **Semantic Search (SPECTER2)** — uses embeddings to find papers that are conceptually similar, even if they use different words. "Outlier identification" would match "anomaly detection" because the *meaning* is similar.
- **Hybrid Search** — we combine both scores (normalized to 0–1) to get the best of both worlds: exact keyword matches AND conceptual matches.
- **Why not just use one?** BM25 alone misses synonyms. Semantic search alone might miss exact term matches. Together they're powerful.

**Resources:**
- [BM25 Explained](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables)
- [rank-bm25 Python Library](https://pypi.org/project/rank-bm25/)

---

## 🔷 10. RAG — Retrieval-Augmented Generation (Advanced)

**Where we use it:** Novelty Checker (Tab 6)

**What to study:**
- **RAG** is the architecture pattern behind the Novelty Checker. It has two steps:
  1. **Retrieval:** Search the vector database for the most relevant chunks using embedding similarity.
  2. **Generation:** Feed those retrieved chunks + the user's question to an LLM and let it generate an informed answer.
- **Why RAG?** LLMs don't have access to your private data (your uploaded papers). RAG bridges that gap by *retrieving* relevant context from your database and injecting it into the prompt before sending it to the LLM.
- **Our implementation:** User types a research idea → we embed it with SPECTER2 → we search pgvector for the top 5 matching chunks → we pass those chunks + the idea to the LLM with a "peer reviewer" prompt → the LLM tells us if the idea is novel.

**Resources:**
- [RAG Explained (AWS)](https://aws.amazon.com/what-is/retrieval-augmented-generation/)
- [LangChain RAG Tutorial](https://python.langchain.com/docs/tutorials/rag/)

---

## 🔷 11. API Integration & Error Handling (Advanced)

**Where we use it:** `modules/literature.py`, `modules/analyzer.py`

**What to study:**
- **REST APIs** — how HTTP `GET`/`POST` requests work, what JSON responses look like.
- **Semantic Scholar API** — how we query it with fields like `title`, `abstract`, `citationCount`.
- **Rate Limiting (HTTP 429)** — APIs limit how many requests you can send. We handle this by falling back to the OpenAlex API.
- **Fallback Pattern** — if Gemini model A fails, we try model B, then C. This is a **retry with fallback** pattern.
- **Error handling in Python** — `try/except` blocks, logging errors gracefully instead of crashing the app.

**Resources:**
- [Semantic Scholar API Docs](https://api.semanticscholar.org/)
- [OpenAlex API Docs](https://docs.openalex.org/)
- [HTTP Status Codes Explained](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status)

---

## Quick Concept Map

```text
User uploads PDF
    │
    ├── PyMuPDF ──────── extracts text + thumbnail
    ├── Regex ────────── counts metrics
    ├── LangChain ────── chunks the text
    │
    ├── Ollama / Gemini ── analyzes via prompts (LLM)
    │       │
    │       └── Prompt Engineering ── forces JSON output
    │
    ├── SPECTER2 ──────── converts chunks to vectors (embeddings)
    ├── PostgreSQL ─────── stores everything
    │       │
    │       └── pgvector ── enables vector similarity search
    │
    ├── Semantic Scholar ── finds related papers (API)
    │       │
    │       └── BM25 + SPECTER2 ── hybrid ranking
    │
    └── RAG ──────────── Novelty Checker
            │
            ├── Retrieval ── pgvector similarity search
            └── Generation ── LLM peer-review analysis
```

---

*Last updated: September 2026 · Team PaperForge*
