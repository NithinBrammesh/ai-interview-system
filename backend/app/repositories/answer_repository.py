from sqlalchemy.orm import Session

from backend.app.models.answer import Answer


class AnswerRepository:
    def __init__(self, db: Session):
        self.db = db

    def save_answer(
        self,
        question_id: int,
        answer_text: str,
        score: int = None,
        feedback: str = None,
    ) -> Answer:
        answer = Answer(
            question_id=question_id,
            answer_text=answer_text,
            score=score,
            feedback=feedback,
        )
        self.db.add(answer)
        self.db.commit()
        self.db.refresh(answer)
        return answer

    def get_by_question_id(self, question_id: int) -> Answer | None:
        return self.db.query(Answer).filter(Answer.question_id == question_id).first()

    def get_all_by_session_id(self, session_id: int) -> list[Answer]:
        from backend.app.models.question import Question

        return (
            self.db.query(Answer)
            .join(Question, Answer.question_id == Question.id)
            .filter(Question.session_id == session_id)
            .order_by(Question.question_number)
            .all()
        )