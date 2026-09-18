import pymupdf as fitz
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter

def extract_pdf(pdf_file):
    document = fitz.open(stream=pdf_file.read(), filetype="pdf")
    pages = []
    for page_number, page in enumerate(document, start=1):
        text = page.get_text("text")
        pages.append({"page": page_number, "text": text})
    document.close()
    return pages

def get_full_text(pages):
    full_text = ""
    for page in pages:
        full_text += f"\n\n--- PAGE {page['page']} ---\n\n" + page["text"]
    return full_text

def extract_sections(full_text):
    sections = {}
    header_pattern = re.compile(
        r"(?im)^\s*(?:\d+(?:\.\d+)*\.?\s+|[IVX]+\.?\s+)?(abstract|introduction|background|related work|methodology|method|approach|experiments?|results?|discussion|conclusion|future work|references)\s*$"
    )
    
    lines = full_text.split('\n')
    current_section = "General"
    sections[current_section] = []
    
    for line in lines:
        match = header_pattern.match(line)
        if match:
            current_section = match.group(1).title()
            if current_section not in sections:
                sections[current_section] = []
        sections[current_section].append(line)
    
    for k in sections:
        sections[k] = "\n".join(sections[k])
    
    return sections

def get_chunks(full_text):
    sections = extract_sections(full_text)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )
    
    chunks = []
    for sec_name, sec_text in sections.items():
        if sec_text.strip():
            sec_chunks = text_splitter.split_text(sec_text)
            for c in sec_chunks:
                chunks.append(f"[{sec_name}] {c}")
                
    return chunks

def get_pdf_thumbnail(pdf_bytes):
    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
        page = document.load_page(0)
        # Create a small thumbnail (scale down to ~20%)
        pix = page.get_pixmap(matrix=fitz.Matrix(0.2, 0.2))
        img_bytes = pix.tobytes("png")
        document.close()
        return img_bytes
    except Exception as e:
        print(f"Thumbnail extraction failed: {e}")
        return None