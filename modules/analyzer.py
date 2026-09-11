import os
from dotenv import load_dotenv
from google import genai

from modules.prompts import (
    PAPER_ANALYSIS_PROMPT,
    GAP_PROMPT,
    QA_PROMPT
)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if API_KEY:
    client = genai.Client(api_key=API_KEY)
else:
    client = None


# Preferred models with fallback order in case of temporary high demand / 503 errors
DEFAULT_MODELS = [
    os.getenv("GEMINI_MODEL", "gemini-3.5-flash"),
    "gemini-3.5-flash-lite",
    "gemini-flash-latest",
    "gemini-3.6-flash"
]
MODELS = list(dict.fromkeys(DEFAULT_MODELS))


def ask_ai(prompt):

    if client is None:
        return (
            "⚠️ GEMINI_API_KEY not found. "
            "Please check your .env file."
        )

    last_error = None
    for model_name in MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            return response.text
        except Exception as e:
            last_error = e
            continue

    return f"AI Error: {str(last_error)}"


def analyze_paper(paper_text):

    prompt = (
        PAPER_ANALYSIS_PROMPT
        + "\n\n"
        + paper_text
    )

    return ask_ai(prompt)


def detect_gaps(paper_text):

    prompt = (
        GAP_PROMPT
        + "\n\n"
        + paper_text
    )

    return ask_ai(prompt)


def answer_question(paper_text, question):

    prompt = QA_PROMPT.format(
        paper=paper_text,
        question=question
    )

    return ask_ai(prompt)