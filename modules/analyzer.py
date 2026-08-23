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


MODEL = "gemini-3.6-flash"


def ask_ai(prompt):

    if client is None:
        return (
            "⚠️ GEMINI_API_KEY not found. "
            "Please check your .env file."
        )

    try:

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        return response.text

    except Exception as e:

        return f"AI Error: {str(e)}"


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