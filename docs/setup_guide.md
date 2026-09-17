# PaperForge: Complete Setup & Execution Guide

Follow these steps carefully from scratch to get PaperForge up and running smoothly.

## Prerequisites

Before starting, ensure you have the following installed on your machine:
- **Python 3.10+** (You are using Python 3.13)
- **Ollama** (For running local AI models)
- **PostgreSQL** (Or an account on NeonDB)

---

## Step 1: Clone or Open the Project
Open your terminal and navigate to the project directory:
```bash
cd /Users/explorer/Downloads/PaperForge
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
3. Ensure the `OLLAMA_MODEL` is set to a model you actually have installed (e.g. `qwen3.5:latest`).
4. *(Optional but recommended)* Add your **Semantic Scholar API Key** (`S2_API_KEY`) to avoid rate limit errors (HTTP 429) during literature searches.

## Step 5: Pull the AI Model (Ollama)
The application uses local LLMs via Ollama to extract JSON data and answer questions. Since your `.env` specifies `qwen3.5:latest`, make sure Ollama has it downloaded.

In a separate terminal (or before starting the app), run:
```bash
ollama pull qwen3.5:latest
```
*Note: Make sure the Ollama application is actively running in the background on your Mac.*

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
