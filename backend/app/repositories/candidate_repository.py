from sqlalchemy.orm import Session

from backend.app.models.candidate import Candidate


class CandidateRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, name: str = None, email: str = None, phone: str = None) -> Candidate:
        candidate = Candidate(name=name, email=email, phone=phone)
        self.db.add(candidate)
        self.db.commit()
        self.db.refresh(candidate)
        return candidate

    def get_by_id(self, candidate_id: int) -> Candidate | None:
        return self.db.query(Candidate).filter(Candidate.id == candidate_id).first()

    def get_by_email(self, email: str) -> Candidate | None:
        return self.db.query(Candidate).filter(Candidate.email == email).first()

    def update(self, candidate_id: int, **fields) -> Candidate | None:
        candidate = self.get_by_id(candidate_id)
        if not candidate:
            return None
        for key, value in fields.items():
            setattr(candidate, key, value)
        self.db.commit()
        self.db.refresh(candidate)
        return candidate

    def delete(self, candidate_id: int) -> bool:
        candidate = self.get_by_id(candidate_id)
        if not candidate:
            return False
        self.db.delete(candidate)
        self.db.commit()
        return True