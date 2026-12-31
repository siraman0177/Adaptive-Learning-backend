
from typing import List

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.document import Document
from app.models.exam import Exam
from app.services.storage_service import save_file
from app.services.pdf_service import extract_text_from_pdf
from app.services.rag_pipeline_service import process_document


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/upload")
async def upload_documents(
    exam_id: int = Form(...),
    document_type: str = Form(...),
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()

    if exam is None:
        raise HTTPException(
            status_code=404,
            detail="Exam not found"
        )

    uploaded_documents = []

    for file in files:

        # 1. Validate PDF
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"{file.filename} is not a PDF"
            )

        # 2. Save PDF locally
        file_path = await save_file(file)

        # 3. Extract PDF text
        extracted_text = extract_text_from_pdf(file_path)

        # 4. Save document in PostgreSQL
        document = Document(
            exam_id=exam_id,
            filename=file.filename,
            file_path=file_path,
            document_type=document_type,
            extracted_text=extracted_text,
            status="processing"
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        # 5. Run RAG pipeline
        result = process_document(
            document_id=document.id,
            extracted_text=extracted_text
        )

        # 6. Update document status
        document.status = "processed"
        db.commit()

        # 7. Add to response
        uploaded_documents.append({
            "document_id": document.id,
            "filename": document.filename,
            "document_type": document.document_type,
            "total_chunks": result["total_chunks"],
            "status": document.status
        })

    return {
        "message": "Documents uploaded and indexed successfully",
        "exam_id": exam_id,
        "total_uploaded": len(uploaded_documents),
        "documents": uploaded_documents
    }


@router.get("/exam/{exam_id}")
def get_documents_by_exam(
    exam_id: int,
    db: Session = Depends(get_db)
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()

    if exam is None:
        raise HTTPException(
            status_code=404,
            detail="Exam not found"
        )

    documents = (
        db.query(Document)
        .filter(Document.exam_id == exam_id)
        .all()
    )

    return {
        "exam_id": exam_id,
        "exam_name": exam.name,
        "total_documents": len(documents),
        "documents": [
            {
                "id": document.id,
                "filename": document.filename,
                "document_type": document.document_type,
                "status": document.status,
                "uploaded_at": document.uploaded_at
            }
            for document in documents
        ]
    }
