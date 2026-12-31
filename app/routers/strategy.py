from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.schemas.strategy import StrategyRequest, StrategyResponse
from app.services.strategy_service import generate_study_strategy
from app.services.strategy_service import get_exam_strategies

router = APIRouter(
    prefix="/strategy",
    tags=["Study Strategy"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/generate", response_model=StrategyResponse)
def generate_strategy(
    request: StrategyRequest,
    db: Session = Depends(get_db)
):
    try:
        result = generate_study_strategy(
            db=db,
            exam_id=request.exam_id
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/exam/{exam_id}")
def get_strategies(
    exam_id: int,
    db: Session = Depends(get_db)
):
    strategies = get_exam_strategies(
        db=db,
        exam_id=exam_id
    )

    return [
        {
            "strategy_id": strategy.id,
            "exam_id": strategy.exam_id,
            "strategy": strategy.strategy,
            "created_at": strategy.created_at
        }
        for strategy in strategies
    ]