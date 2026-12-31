import fitz
from pathlib import Path


def extract_text_from_pdf(file_path: str) -> str:

    if not Path(file_path).exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    extracted_text = []

    with fitz.open(file_path) as pdf:

        for page in pdf:
            text = page.get_text()
            extracted_text.append(text)

    return "\n".join(extracted_text)