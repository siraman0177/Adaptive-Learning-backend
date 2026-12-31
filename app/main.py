
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import test_db_connection, Base, engine
from app import models
from app.routers.exam import router as exam_router
from app.routers.document import router as document_router
from app.routers.chat import router as chat_router
from app.routers.strategy import router as strategy_router
from app.routers.mock_test import router as mock_test_router
from app.routers.performance import router as performance_router
from app.routers.adaptive_plan import router as adaptive_plan_router
from app.routers.study_session import router as study_session_router
from app.routers.study_progress import router as study_progress_router
from app.routers.adaptive_priority import router as adaptive_priority_router
from app.routers.reschedule import router as reschedule_router


app = FastAPI(
    title="Adaptive Learning Engine",
    description="AI-powered adaptive exam preparation system",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "https://adaptive-learning-frontend.vercel.app",
    "https://adaptive-learning-frontend-4jvncl16q.vercel.app"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    test_db_connection()
    Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "Adaptive Learning Engine API is running"}


app.include_router(exam_router)
app.include_router(document_router)
app.include_router(chat_router)
app.include_router(strategy_router)
app.include_router(mock_test_router)
app.include_router(performance_router)
app.include_router(adaptive_plan_router)
app.include_router(study_session_router)
app.include_router(study_progress_router)
app.include_router(adaptive_priority_router)
app.include_router(reschedule_router)


Base.metadata.create_all(bind=engine)
