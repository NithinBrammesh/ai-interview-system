from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from backend.app.database.base import Base


class Answer(Base):
    __tablename__ = "answers"

    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False, unique=True)

    answer_text = Column(Text, nullable=False)

    # matches AnswerEvaluator.evaluate() output: {"score", "feedback", "raw"}
    score = Column(Integer, nullable=True)
    feedback = Column(Text, nullable=True)

    answered_at = Column(DateTime(timezone=True), server_default=func.now())

    question = relationship("Question", back_populates="answer")