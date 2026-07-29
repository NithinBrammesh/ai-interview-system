from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database.base import Base
from backend.app.models.candidate import Candidate


def test_candidate_model_creates_and_saves():
    # in-memory SQLite, isolated from your real interview.db
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    candidate = Candidate(name="Nithin B", email="test@example.com", phone="1234567890")
    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    assert candidate.id is not None
    assert candidate.name == "Nithin B"
    assert candidate.created_at is not None

    db.close()