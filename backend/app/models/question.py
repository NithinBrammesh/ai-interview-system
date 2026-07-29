from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from backend.app.database.base import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)

    question_number = Column(Integer, nullable=False)
    question_text = Column(Text, nullable=False)

    # matches QuestionGenerator.generate_question() output
    source_skill = Column(JSON, nullable=True)   # list[str], from "source_skills"
    source_context = Column(Text, nullable=True)  # from "source_context"

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    session = relationship("InterviewSession", back_populates="questions")
    answer = relationship("Answer", back_populates="question", uselist=False)