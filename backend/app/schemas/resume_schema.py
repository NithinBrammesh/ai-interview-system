from pydantic import BaseModel


class ResumeUploadResponse(BaseModel):
    candidate_id: int
    resume_id: int
    skills: list[str]