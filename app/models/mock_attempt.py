from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class MockAttempt(Base):
    __tablename__ = "mock_attempts"

    id = Column(Integer, primary_key=True, index=True)

    mock_test_id = Column(
        Integer,
        ForeignKey("mock_tests.id"),
        nullable=False
    )

    answers = Column(Text, nullable=False)

    score = Column(Integer, nullable=True)

    total_questions = Column(Integer, nullable=False)

    submitted_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )