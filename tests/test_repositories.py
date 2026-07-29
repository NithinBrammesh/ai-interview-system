from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database.base import Base
from backend.app.models import Candidate, Resume, InterviewSession, Question, Answer  # noqa: F401 (registers models)
from backend.app.repositories.candidate_repository import CandidateRepository
from backend.app.repositories.resume_repository import ResumeRepository
from backend.app.repositories.interview_repository import InterviewRepository
from backend.app.repositories.question_repository import QuestionRepository
from backend.app.repositories.answer_repository import AnswerRepository


def test_repositories_full_flow():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    candidate_repo = CandidateRepository(db)
    resume_repo = ResumeRepository(db)
    interview_repo = InterviewRepository(db)
    question_repo = QuestionRepository(db)
    answer_repo = AnswerRepository(db)

    # Candidate
    candidate = candidate_repo.create(name="Nithin B", email="nithin@example.com", phone="1234567890")
    assert candidate_repo.get_by_email("nithin@example.com").id == candidate.id

    # Resume — save, then re-save to confirm "keep only latest" behavior
    resume_repo.save_resume(candidate.id, "resume_v1.pdf", "text v1", ["python"])
    resume = resume_repo.save_resume(candidate.id, "resume_v2.pdf", "text v2", ["python", "kafka"])
    assert resume.filename == "resume_v2.pdf"
    assert resume_repo.get_by_candidate_id(candidate.id).filename == "resume_v2.pdf"

    # Interview session
    session = interview_repo.create_session(candidate.id, role="Backend Engineer")
    assert session.status == "in_progress"

    # Question
    question = question_repo.save_question(
        session_id=session.id,
        question_number=1,
        question_text="Explain Kafka consumer groups.",
        source_skill=["kafka"],
        source_context="Kafka consumer groups allow parallel consumption...",
    )
    assert question_repo.get_by_session_and_number(session.id, 1).id == question.id

    # Answer
    answer = answer_repo.save_answer(
        question_id=question.id,
        answer_text="Consumer groups let multiple consumers share partition load.",
        score=8,
        feedback="Good understanding.",
    )
    assert answer_repo.get_by_question_id(question.id).score == 8

    # Finish session
    finished = interview_repo.finish_session(
        session.id,
        overall_score=8.0,
        strengths="Strong Kafka knowledge",
        weaknesses="Could improve on failure handling",
        recommendation="Hire",
        summary="Solid backend candidate.",
    )
    assert finished.status == "completed"
    assert finished.completed_at is not None

    db.close()