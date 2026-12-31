from pydantic import BaseModel


class StrategyRequest(BaseModel):
    exam_id: int


class StrategyResponse(BaseModel):
    strategy_id: int
    exam_id: int
    strategy: str