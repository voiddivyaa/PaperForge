import pymupdf as fitz
import re


def extract_pdf(pdf_file):

    document = fitz.open(
        stream=pdf_file.read(),
        filetype="pdf"
    )

    pages = []

    for page_number, page in enumerate(document, start=1):

        text = page.get_text("text")

        pages.append({
            "page": page_number,
            "text": text
        })

    document.close()

    return pages


def get_full_text(pages):

    full_text = ""

    for page in pages:
        full_text += (
            f"\n\n--- PAGE {page['page']} ---\n\n"
            + page["text"]
        )

    return full_text