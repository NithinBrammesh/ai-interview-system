from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database.base import Base
from backend.app.models import Candidate, Resume, InterviewSession, Question, Answer  # noqa: F401
from backend.app.rag.pipeline import RAGPipeline
from backend.app.services.resume_service import ResumeService
from backend.app.services.question_service import QuestionService
from backend.app.services.interview_service import InterviewService
from backend.app.services.summary_service import SummaryService

RESUME_PATH = "uploads/resumes/sample_resume.pdf"
PDF_PATH = "knowledge_base/books/hundred_page_ml_book.pdf"
TEST_COLLECTION = "test_services_kb"


class FakeQuestionGenerator:
    def generate_question(self, skills, role, context):
        skill = skills[0] if skills else "general concepts"
        return {
            "question": f"Explain {skill} in the context of {role}.",
            "role": role,
            "source_skills": skills,
            "source_context": context,
        }


class FakeAnswerEvaluator:
    def evaluate(self, question, context, answer):
        return {"score": 8, "feedback": "Solid answer.", "raw": "Score: 8\nFeedback: Solid answer."}


def make_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    return Session()


def test_full_service_flow_start_to_summary():
    db = make_db()

    # ingest real book once so RAG retrieval is genuine, not faked
    pipeline = RAGPipeline(collection_name=TEST_COLLECTION)
    pipeline.ingest_pdf(PDF_PATH, source="Test Book", reset=True)

    # 1. Resume upload
    resume_service = ResumeService(db)
    upload_result = resume_service.upload_resume(
        resume_path=RESUME_PATH,
        filename="sample_resume.pdf",
        candidate_name="Nithin B",
        candidate_email="nithin@example.com",
    )
    candidate_id = upload_result["candidate_id"]
    assert len(upload_result["skills"]) > 0

    # Override skills to guarantee reliable retrieval against the ML book
    # (real resume skills are backend-focused, not in this knowledge base)
    from backend.app.repositories.resume_repository import ResumeRepository
    ResumeRepository(db).update_resume(candidate_id, skills=["machine learning", "deep learning"])

    # 2. Wire services with fakes for the AI layer
    question_service = QuestionService(
        db, pipeline=pipeline, question_generator=FakeQuestionGenerator()
    )
    interview_service = InterviewService(
        db, question_service=question_service, answer_evaluator=FakeAnswerEvaluator()
    )
    summary_service = SummaryService(db)

    # 3. Start interview -> generates question 1
    start_result = interview_service.start_interview(candidate_id, role="AI/ML Engineer")
    session_id = start_result["session_id"]
    question_id = start_result["question"]["question_id"]

    assert start_result["question"]["question_text"]
    print("\nQ1:", start_result["question"]["question_text"])
    print("Query used:", start_result["question"]["query_used"])

    # 4. Submit answer -> triggers evaluation + next question
    answer_result = interview_service.submit_answer(
        session_id, question_id, "Supervised learning uses labeled data to train a model."
    )
    assert answer_result["score"] == 8
    assert answer_result["interview_complete"] is False
    assert "next_question" in answer_result

    print("Q2:", answer_result["next_question"]["question_text"])
    assert answer_result["next_question"]["question_text"] != start_result["question"]["question_text"], \
        "Q2 should not repeat Q1's topic"

    # 5. Fast-forward: simulate remaining questions being answered
    # (force question_number to 10 to hit the completion branch)
    from backend.app.repositories.question_repository import QuestionRepository
    q_repo = QuestionRepository(db)
    last_question = q_repo.get_by_id(answer_result["next_question"]["question_id"])
    last_question.question_number = 10
    db.commit()

    final_result = interview_service.submit_answer(
        session_id, last_question.id, "Final answer for the session."
    )
    assert final_result["interview_complete"] is True

    # 6. Generate summary
    summary = summary_service.generate_summary(session_id)
    print("\nSummary:", summary)

    assert summary["overall_score"] == 8.0
    assert summary["recommendation"] == "Hire"

    db.close()