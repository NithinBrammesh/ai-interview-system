import shutil
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Form
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.services.resume_service import ResumeService
from backend.app.schemas.resume_schema import ResumeUploadResponse

router = APIRouter(prefix="/resume", tags=["Resume"])

UPLOAD_DIR = Path("uploads/resumes")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    candidate_name: str = Form(None),
    candidate_email: str = Form(None),
    candidate_phone: str = Form(None),
    db: Session = Depends(get_db),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    saved_path = UPLOAD_DIR / file.filename
    with saved_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        resume_service = ResumeService(db)
        result = resume_service.upload_resume(
            resume_path=str(saved_path),
            filename=file.filename,
            candidate_name=candidate_name,
            candidate_email=candidate_email,
            candidate_phone=candidate_phone,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process resume: {e}")

    return result