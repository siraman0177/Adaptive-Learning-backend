from pathlib import Path
from app.services.pdf_service import extract_text_from_pdf

UPLOAD_DIR = Path("uploads")

pdf_files = list(UPLOAD_DIR.glob("*.pdf"))

if not pdf_files:
    print("No PDF files found in uploads folder.")

for pdf_path in pdf_files:
    print(f"\n{'=' * 50}")
    print(f"Processing: {pdf_path.name}")
    print(f"{'=' * 50}")

    text = extract_text_from_pdf(str(pdf_path))

    print(text[:2000])