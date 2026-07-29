from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.database.base import Base
from backend.app.database.session import engine
from backend.app.models import Candidate, Resume, InterviewSession, Question, Answer  # noqa: F401
from backend.app.api import resume, interview

# Creates tables on startup if they don't exist yet.
# Fine for this project's scope; a production app would use Alembic migrations instead.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Interview System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this once the frontend origin is known
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resume.router)
app.include_router(interview.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}