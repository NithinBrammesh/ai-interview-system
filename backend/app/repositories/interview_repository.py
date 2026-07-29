from sqlalchemy.orm import Session

from backend.app.models.interview_session import InterviewSession


class InterviewRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_session(self, candidate_id: int, role: str) -> InterviewSession:
        session = InterviewSession(candidate_id=candidate_id, role=role, status="in_progress")
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def get_by_id(self, session_id: int) -> InterviewSession | None:
        return self.db.query(InterviewSession).filter(InterviewSession.id == session_id).first()

    def finish_session(
        self,
        session_id: int,
        overall_score: float = None,
        strengths: str = None,
        weaknesses: str = None,
        recommendation: str = None,
        summary: str = None,
    ) -> InterviewSession | None:
        from datetime import datetime, timezone

        session = self.get_by_id(session_id)
        if not session:
            return None

        session.status = "completed"
        session.completed_at = datetime.now(timezone.utc)
        session.overall_score = overall_score
        session.strengths = strengths
        session.weaknesses = weaknesses
        session.recommendation = recommendation
        session.summary = summary

        self.db.commit()
        self.db.refresh(session)
        return session

    def get_by_candidate_id(self, candidate_id: int) -> list[InterviewSession]:
        return (
            self.db.query(InterviewSession)
            .filter(InterviewSession.candidate_id == candidate_id)
            .order_by(InterviewSession.started_at.desc())
            .all()
        )