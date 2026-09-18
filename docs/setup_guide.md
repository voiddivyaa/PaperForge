# PaperForge: Complete Setup & Execution Guide

Follow these steps carefully from scratch to get PaperForge up and running smoothly.

## Prerequisites

Before starting, ensure you have the following installed on your machine:
- **Python 3.10+**
- **Ollama** (For running local AI models)
- **PostgreSQL** (Or an account on NeonDB)

---

## Step 1: Clone or Open the Project
Open your terminal and navigate to the project directory:
Below is for Surya's Macbook -
```bash
cd /Users/explorer/Workspace/Personal/Coding/OpenSource/PaperForge
```

## Step 2: Set up a Virtual Environment
It is highly recommended to use a virtual environment to avoid dependency conflicts.
```bash
# 1. Create the virtual environment (if you haven't already)
python3 -m venv venv

# 2. Activate the virtual environment
source venv/bin/activate
```
*(You must activate the virtual environment every time you start working on the project.)*

## Step 3: Install Dependencies
Install all the required Python libraries.
```bash
pip install -r requirements.txt
```
> [!NOTE]
> We recently added `torchvision` to the `requirements.txt` to fix a `ModuleNotFoundError` related to `transformers` and local embeddings.

## Step 4: Configure the Environment Variables (`.env`)
The project relies on a `.env` file for database, AI, and API configuration.

1. Open the `.env` file in the root directory.
2. Fill in your **NeonDB connection string** (`DATABASE_URL`).
3. **Choose your LLM mode:**
   - **Local (Default):** Set `USE_CLOUD_LLM=false`. Ensure `OLLAMA_MODEL` is set to a model you have installed (e.g. `qwen3.5:latest`).
   - **Cloud (Google Gemini):** Set `USE_CLOUD_LLM=true` and provide your `GEMINI_API_KEY`. Optionally set `GEMINI_MODEL` (defaults to `gemini-3.5-flash`).
4. *(Optional but recommended)* Add your **Semantic Scholar API Key** (`S2_API_KEY`) to avoid rate limit errors (HTTP 429) during literature searches.

## Step 5: Pull the AI Model (Ollama) — *Only if using local LLM*
If you set `USE_CLOUD_LLM=false` (or left it unset), the application uses local LLMs via Ollama. Make sure the model is downloaded:

```bash
ollama pull qwen3.5:latest
```
*Note: Make sure the Ollama application is actively running in the background on your Mac.*

If you set `USE_CLOUD_LLM=true`, you can skip this step entirely — the app will route all AI calls to Google Gemini.

## Step 6: Start the Application
With your virtual environment active, start the Streamlit server:
```bash
streamlit run app.py
```

The application will launch in your default web browser at `http://localhost:8501`.

---

## Troubleshooting common issues

- **`ModuleNotFoundError: No module named 'torchvision'`**: Make sure your virtual environment is activated (`source venv/bin/activate`) and run `pip install torchvision`.
- **"Ollama Error: model not found"**: You forgot to pull the model using Ollama. Run `ollama pull qwen3.5:latest` in your terminal.
- **"Failed to parse structured JSON from model"**: Ollama might be returning empty strings if you use strict formatting. We have already updated `analyzer.py` to handle this dynamically.
- **"AI Error: ..." when using Gemini**: Ensure your `GEMINI_API_KEY` is valid and that `USE_CLOUD_LLM=true` is set in `.env`. The app will automatically try fallback Gemini models if the primary one fails.
