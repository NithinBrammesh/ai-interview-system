from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database.base import Base
from backend.app.models import Candidate, Resume, InterviewSession, Question, Answer


def test_full_relationship_chain():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    candidate = Candidate(name="Nithin B", email="nithin@example.com", phone="1234567890")
    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    resume = Resume(
        candidate_id=candidate.id,
        filename="sample_resume.pdf",
        raw_text="Backend engineer with Kafka, Redis experience...",
        skills=["kafka", "redis", "docker"],
    )
    db.add(resume)

    session = InterviewSession(candidate_id=candidate.id, role="Backend Engineer")
    db.add(session)
    db.commit()
    db.refresh(session)

    question = Question(
        session_id=session.id,
        question_number=1,
        question_text="Explain Kafka consumer groups.",
        source_skill=["kafka"],
        source_context="Kafka consumer groups allow parallel consumption...",
    )
    db.add(question)
    db.commit()
    db.refresh(question)

    answer = Answer(
        question_id=question.id,
        answer_text="Consumer groups let multiple consumers share partition load...",
        score=8,
        feedback="Good understanding, could mention rebalancing.",
    )
    db.add(answer)
    db.commit()

    # verify relationships resolve both directions
    db.refresh(candidate)
    assert candidate.resume.filename == "sample_resume.pdf"
    assert len(candidate.interview_sessions) == 1
    assert candidate.interview_sessions[0].questions[0].question_text == "Explain Kafka consumer groups."
    assert candidate.interview_sessions[0].questions[0].answer.score == 8

    db.close()