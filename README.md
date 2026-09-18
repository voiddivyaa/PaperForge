<h1 align="center">📚 PaperForge</h1>

<p align="center">
  <strong>An AI-Powered Research Intelligence Platform</strong><br>
  <em>Understand → Analyze → Discover → Research</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/Streamlit-1.x-red.svg" alt="Streamlit">
  <img src="https://img.shields.io/badge/Database-PostgreSQL%20%7C%20pgvector-336791.svg" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/AI-Ollama%20%7C%20Gemini-orange.svg" alt="AI Models">
</p>

---

## 🌟 Overview

PaperForge transforms static research papers (PDFs) into an interactive research journey. It goes beyond simple reading by using AI to extract structured insights, detect research gaps, find related literature, and validate the novelty of your own research ideas.

Built with **Streamlit**, **pgvector**, and **Local/Cloud LLMs**, PaperForge is designed as an MVP for data science and research workflows.

## ✨ Key Features

- 📑 **Multi-Paper Processing:** Upload multiple PDFs, navigate via visual paper cards, and isolate analysis state per paper.
- 🧠 **Intelligent Data Extraction:** Automatically extracts the research problem, methodology, experiments, results, and limitations.
- 📊 **Static Analysis:** Instantly counts pages, words, sections, references, citations, figures, tables, and equations.
- 🚨 **Gap Detection:** Identifies limitations, unexplored areas, and potential research opportunities.
- 📚 **Research Evolution:** Hybrid search (BM25 + SPECTER2) to find related scholarly papers via the Semantic Scholar API.
- 💬 **Research Q&A:** Chat directly with your uploaded paper.
- 💡 **Novelty Checker:** Propose a research idea and use Retrieval-Augmented Generation (RAG) to check if the methodology already exists in the uploaded literature.

## 🛠️ Technology Stack

- **Frontend:** Streamlit
- **PDF Processing:** PyMuPDF (`fitz`) for text extraction and thumbnails, LangChain for chunking
- **AI / LLMs:** Dual-mode (Local Ollama running Qwen3.5, or Cloud Google Gemini)
- **Database:** PostgreSQL with the `pgvector` extension
- **Embeddings:** `allenai/specter2_base` via SentenceTransformers
- **Literature Retrieval:** Semantic Scholar API (with OpenAlex fallback)

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/) (if using local AI)
- PostgreSQL (or NeonDB)

### 2. Setup Environment
```bash
git clone <your-repo-url>
cd PaperForge
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root directory:
```env
# Database Configuration
DATABASE_URL="postgresql://user:password@localhost:5432/paperforge"

# AI Configuration (Choose Local or Cloud)
USE_CLOUD_LLM=true
GEMINI_API_KEY="your-gemini-api-key"
# OR
OLLAMA_MODEL="qwen3.5:latest"

# Optional
S2_API_KEY="your-semantic-scholar-api-key"
```

### 4. Run the Application
If using local AI, ensure you pull the model first:
```bash
ollama pull qwen3.5:latest
```

Start the Streamlit server:
```bash
streamlit run app.py
```

## 📖 Documentation

Detailed documentation is available in the `docs/` directory:
- [Architecture & Modules](docs/architecture.md)
- [Implemented Features](docs/implemented_features.md)
- [Setup Guide](docs/setup_guide.md)
- [Things to Learn](docs/things_to_learn.md) (Great for onboarding new team members!)

## 👥 Team

© 2026 Team PaperForge
