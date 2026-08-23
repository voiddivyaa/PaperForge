import re


def calculate_metrics(pages):

    full_text = "\n".join(
        page["text"] for page in pages
    )

    words = re.findall(
        r"\b[A-Za-z][A-Za-z0-9'-]*\b",
        full_text
    )

    # Section-like headings
    sections = re.findall(
        r"(?im)^\s*(?:\d+(?:\.\d+)*\.?\s+)?"
        r"(abstract|introduction|background|related work|"
        r"methodology|method|approach|experiments?|"
        r"results?|discussion|conclusion|future work|references)"
        r"\s*$",
        full_text
    )

    # Figures
    figures = re.findall(
        r"(?i)\b(?:figure|fig\.?)\s*\d+",
        full_text
    )

    # Tables
    tables = re.findall(
        r"(?i)\btable\s*\d+",
        full_text
    )

    # Numbered citations: [1], [2], [3]
    citations = re.findall(
        r"\[\s*\d+(?:\s*[-,]\s*\d+)*\s*\]",
        full_text
    )

    # Equations: simple numbered equations
    equations = re.findall(
        r"\(\s*\d+\s*\)",
        full_text
    )

    # Reference entries
    reference_section = re.search(
        r"(?is)\breferences\b(.*)$",
        full_text
    )

    reference_count = 0

    if reference_section:

        reference_text = reference_section.group(1)

        reference_count = len(
            re.findall(
                r"(?m)^\s*(?:\[\d+\]|\d+\.)",
                reference_text
            )
        )

    return {
        "pages": len(pages),
        "words": len(words),
        "characters": len(full_text),
        "sections": len(set(
            section.lower() for section in sections
        )),
        "figures": len(set(figures)),
        "tables": len(set(tables)),
        "citations": len(set(citations)),
        "equations": len(set(equations)),
        "references": reference_count
    }