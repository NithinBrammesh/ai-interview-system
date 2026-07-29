from backend.app.repositories.candidate_repository import CandidateRepository
from backend.app.repositories.resume_repository import ResumeRepository
from backend.app.repositories.interview_repository import InterviewRepository
from backend.app.repositories.question_repository import QuestionRepository
from backend.app.repositories.answer_repository import AnswerRepository
from backend.app.services.question_service import QuestionService
from backend.app.services.summary_service import SummaryService
from backend.app.ai.answer_evaluator import AnswerEvaluator

TOTAL_QUESTIONS = 5


class InterviewService:
    def __init__(
        self,
        db,
        question_service: QuestionService = None,
        answer_evaluator: AnswerEvaluator = None,
    ):
        self.db = db
        self.candidate_repo = CandidateRepository(db)
        self.resume_repo = ResumeRepository(db)
        self.interview_repo = InterviewRepository(db)
        self.question_repo = QuestionRepository(db)
        self.answer_repo = AnswerRepository(db)
        self.question_service = question_service or QuestionService(db)
        self.answer_evaluator = answer_evaluator or AnswerEvaluator()

    def start_interview(self, candidate_id: int, role: str) -> dict:
        resume = self.resume_repo.get_by_candidate_id(candidate_id)
        if not resume:
            raise ValueError(f"No resume found for candidate_id={candidate_id}")

        session = self.interview_repo.create_session(candidate_id, role=role)

        first_question = self.question_service.generate_and_save_question(
            session_id=session.id,
            question_number=1,
            skills=resume.skills or [],
            role=role,
        )

        return {"session_id": session.id, "question": first_question}

    def submit_answer(self, session_id: int, question_id: int, answer_text: str) -> dict:
        question = self.question_repo.get_by_id(question_id)
        if not question:
            raise ValueError(f"Question not found: {question_id}")

        evaluation = self.answer_evaluator.evaluate(
            question=question.question_text,
            context=question.source_context or "",
            answer=answer_text,
        )

        self.answer_repo.save_answer(
            question_id=question_id,
            answer_text=answer_text,
            score=evaluation["score"],
            feedback=evaluation["feedback"],
        )

        result = {"score": evaluation["score"], "feedback": evaluation["feedback"]}

        # LAST QUESTION -> generate summary and end the interview
        if question.question_number >= TOTAL_QUESTIONS:
            summary_service = SummaryService(self.db)
            summary = summary_service.generate_summary(session_id)

            result["interview_complete"] = True
            result["overall_score"] = summary["overall_score"]
            result["strengths"] = summary["strengths"]
            result["weaknesses"] = summary["weaknesses"]
            result["recommendation"] = summary["recommendation"]
            result["summary"] = summary["summary"]
            return result

        # OTHERWISE -> generate the next question and continue
        session = self.interview_repo.get_by_id(session_id)
        resume = self.resume_repo.get_by_candidate_id(session.candidate_id)

        asked_questions = self.question_repo.get_by_session_id(session_id)
        asked_skills = []
        for q in asked_questions:
            if q.source_skill:
                asked_skills.extend(q.source_skill)

        next_question = self.question_service.generate_and_save_question(
            session_id=session_id,
            question_number=question.question_number + 1,
            skills=resume.skills or [],
            role=session.role,
            asked_skills=asked_skills,
        )

        result["interview_complete"] = False
        result["next_question"] = next_question
        return result