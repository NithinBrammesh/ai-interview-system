from backend.app.resume.resume_parser import ResumeParser
from backend.app.repositories.candidate_repository import CandidateRepository
from backend.app.repositories.resume_repository import ResumeRepository


class ResumeService:
    def __init__(self, db):
        self.candidate_repo = CandidateRepository(db)
        self.resume_repo = ResumeRepository(db)

    def upload_resume(
        self,
        resume_path: str,
        filename: str,
        candidate_name: str = None,
        candidate_email: str = None,
        candidate_phone: str = None,
    ) -> dict:
        parser = ResumeParser(resume_path)
        profile = parser.parse()

        candidate = None
        if candidate_email:
            candidate = self.candidate_repo.get_by_email(candidate_email)

        if not candidate:
            candidate = self.candidate_repo.create(
                name=candidate_name,
                email=candidate_email or profile.get("email"),
                phone=candidate_phone or profile.get("phone"),
            )

        resume = self.resume_repo.save_resume(
            candidate_id=candidate.id,
            filename=filename,
            raw_text=profile["raw_text"],
            skills=profile["skills"],
        )

        return {
            "candidate_id": candidate.id,
            "resume_id": resume.id,
            "skills": resume.skills,
        }