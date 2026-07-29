from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.services.interview_service import InterviewService
from backend.app.services.summary_service import SummaryService
from backend.app.schemas.interview_schema import (
    StartInterviewRequest,
    StartInterviewResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
    InterviewResultResponse,
)

router = APIRouter(prefix="/interview", tags=["Interview"])


@router.post("/start", response_model=StartInterviewResponse)
def start_interview(payload: StartInterviewRequest, db: Session = Depends(get_db)):
    service = InterviewService(db)
    try:
        result = service.start_interview(payload.candidate_id, role=payload.role)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return result


@router.post("/answer", response_model=SubmitAnswerResponse)
def submit_answer(payload: SubmitAnswerRequest, db: Session = Depends(get_db)):
    service = InterviewService(db)
    try:
        result = service.submit_answer(
            payload.session_id, payload.question_id, payload.answer_text
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    if result.get("interview_complete"):
        SummaryService(db).generate_summary(payload.session_id)

    return result


@router.get("/{session_id}/result", response_model=InterviewResultResponse)
def get_result(session_id: int, db: Session = Depends(get_db)):
    from backend.app.repositories.interview_repository import InterviewRepository

    session = InterviewRepository(db).get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    return {
        "overall_score": session.overall_score,
        "strengths": session.strengths,
        "weaknesses": session.weaknesses,
        "recommendation": session.recommendation,
        "summary": session.summary,
    }