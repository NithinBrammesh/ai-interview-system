from sqlalchemy.orm import Session

from backend.app.models.question import Question


class QuestionRepository:
    def __init__(self, db: Session):
        self.db = db

    def save_question(
        self,
        session_id: int,
        question_number: int,
        question_text: str,
        source_skill: list[str] = None,
        source_context: str = None,
    ) -> Question:
        question = Question(
            session_id=session_id,
            question_number=question_number,
            question_text=question_text,
            source_skill=source_skill,
            source_context=source_context,
        )
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question

    def get_by_id(self, question_id: int) -> Question | None:
        return self.db.query(Question).filter(Question.id == question_id).first()

    def get_by_session_id(self, session_id: int) -> list[Question]:
        return (
            self.db.query(Question)
            .filter(Question.session_id == session_id)
            .order_by(Question.question_number)
            .all()
        )

    def get_by_session_and_number(self, session_id: int, question_number: int) -> Question | None:
        return (
            self.db.query(Question)
            .filter(Question.session_id == session_id, Question.question_number == question_number)
            .first()
        )