from pydantic import BaseModel


class StartInterviewRequest(BaseModel):
    candidate_id: int
    role: str


class QuestionResponse(BaseModel):
    question_id: int
    question_text: str
    query_used: str | None = None


class StartInterviewResponse(BaseModel):
    session_id: int
    question: QuestionResponse


class SubmitAnswerRequest(BaseModel):
    session_id: int
    question_id: int
    answer_text: str


class SubmitAnswerResponse(BaseModel):
    score: int | None = None
    feedback: str | None = None
    interview_complete: bool
    next_question: QuestionResponse | None = None
    overall_score: float | None = None
    strengths: str | None = None
    weaknesses: str | None = None
    recommendation: str | None = None
    summary: str | None = None


class InterviewResultResponse(BaseModel):
    overall_score: float | None = None
    strengths: str | None = None
    weaknesses: str | None = None
    recommendation: str | None = None
    summary: str | None = None