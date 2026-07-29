from sqlalchemy.orm import Session

from backend.app.models.resume import Resume


class ResumeRepository:
    def __init__(self, db: Session):
        self.db = db

    def save_resume(
        self,
        candidate_id: int,
        filename: str,
        raw_text: str,
        skills: list[str],
    ) -> Resume:
        """
        Creates a new resume, or overwrites the existing one for this
        candidate (per the 'keep only latest resume' design decision).
        """
        existing = self.get_by_candidate_id(candidate_id)
        if existing:
            existing.filename = filename
            existing.raw_text = raw_text
            existing.skills = skills
            self.db.commit()
            self.db.refresh(existing)
            return existing

        resume = Resume(
            candidate_id=candidate_id,
            filename=filename,
            raw_text=raw_text,
            skills=skills,
        )
        self.db.add(resume)
        self.db.commit()
        self.db.refresh(resume)
        return resume

    def get_by_candidate_id(self, candidate_id: int) -> Resume | None:
        return self.db.query(Resume).filter(Resume.candidate_id == candidate_id).first()

    def update_resume(self, candidate_id: int, **fields) -> Resume | None:
        resume = self.get_by_candidate_id(candidate_id)
        if not resume:
            return None
        for key, value in fields.items():
            setattr(resume, key, value)
        self.db.commit()
        self.db.refresh(resume)
        return resume