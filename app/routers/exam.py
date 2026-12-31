from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.exam import Exam
from app.schemas.exam import ExamCreate, ExamResponse

router = APIRouter(
    prefix="/exams",
    tags=["Exams"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=ExamResponse)
def create_exam(
    exam_data: ExamCreate,
    db: Session = Depends(get_db)
):
    new_exam = Exam(
        name=exam_data.name,
        exam_date=exam_data.exam_date,
        syllabus=exam_data.syllabus
    )

    db.add(new_exam)
    db.commit()
    db.refresh(new_exam)

    return new_exam

@router.get("/", response_model=list[ExamResponse])
def get_all_exams(db: Session = Depends(get_db)):
    exams = db.query(Exam).all()
    return exams

@router.get("/{exam_id}", response_model=ExamResponse)
def get_exam_by_id(
    exam_id: int,
    db: Session = Depends(get_db)
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()

    if exam is None:
        raise HTTPException(
            status_code=404,
            detail="Exam not found"
        )

    return exam

@router.put("/{exam_id}", response_model=ExamResponse)
def update_exam(
    exam_id: int,
    exam_data: ExamCreate,
    db: Session = Depends(get_db)
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()

    if exam is None:
        raise HTTPException(
            status_code=404,
            detail="Exam not found"
        )

    exam.name = exam_data.name
    exam.exam_date = exam_data.exam_date
    exam.syllabus = exam_data.syllabus

    db.commit()
    db.refresh(exam)

    return exam

@router.delete("/{exam_id}")
def delete_exam(
    exam_id: int,
    db: Session = Depends(get_db)
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()

    if exam is None:
        raise HTTPException(
            status_code=404,
            detail="Exam not found"
        )

    db.delete(exam)
    db.commit()

    return {
        "message": "Exam deleted successfully",
        "exam_id": exam_id
    }
    
    