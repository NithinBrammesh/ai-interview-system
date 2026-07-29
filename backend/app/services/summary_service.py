from backend.app.repositories.answer_repository import AnswerRepository
from backend.app.repositories.interview_repository import InterviewRepository


class SummaryService:
    def __init__(self, db):
        self.answer_repo = AnswerRepository(db)
        self.interview_repo = InterviewRepository(db)

    def generate_summary(self, session_id: int) -> dict:
        answers = self.answer_repo.get_all_by_session_id(session_id)
        scores = [a.score for a in answers if a.score is not None]

        overall_score = round(sum(scores) / len(scores), 2) if scores else 0.0

        strong = [a for a in answers if a.score is not None and a.score >= 7]
        weak = [a for a in answers if a.score is not None and a.score < 5]

        strengths = f"{len(strong)} strong answers (score >= 7) out of {len(answers)}."
        weaknesses = (
            f"{len(weak)} weak answers (score < 5) out of {len(answers)}."
            if weak else "No significant weak areas identified."
        )
        recommendation = "Hire" if overall_score >= 7 else "Consider" if overall_score >= 5 else "No Hire"

        session = self.interview_repo.finish_session(
            session_id,
            overall_score=overall_score,
            strengths=strengths,
            weaknesses=weaknesses,
            recommendation=recommendation,
            summary=f"Candidate answered {len(answers)} questions with an average score of {overall_score}/10.",
        )

        return {
            "overall_score": session.overall_score,
            "strengths": session.strengths,
            "weaknesses": session.weaknesses,
            "recommendation": session.recommendation,
            "summary": session.summary,
        }