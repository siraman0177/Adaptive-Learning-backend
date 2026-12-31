
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    Boolean,
    Float,
    DateTime,
    ForeignKey
)

from sqlalchemy.sql import func
from app.database import Base


class StudySession(Base):

    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)

    exam_id = Column(
        Integer,
        ForeignKey("exams.id"),
        nullable=False
    )

    topic = Column(String(200), nullable=False)

    accuracy = Column(Float, nullable=True)

    priority = Column(String(50), nullable=False)

    duration_minutes = Column(Integer, nullable=False)

    task = Column(Text, nullable=False)

    scheduled_date = Column(Date, nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="pending"
    )

    is_completed = Column(
        Boolean,
        default=False,
        nullable=False
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
