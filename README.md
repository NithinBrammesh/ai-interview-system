# AI Interview System

An AI-powered, role-based candidate screening platform that simulates a structured technical interview. Interview questions are not templated — they're dynamically generated based on a candidate's parsed resume, the selected job role, and content retrieved from a role-specific knowledge base using Retrieval-Augmented Generation (RAG).

Built as an extended, production-style implementation of the PGAGI AI/ML & Backend Engineering Intern Assignment.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Complete System Flow](#complete-system-flow)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Running the Backend](#running-the-backend)
- [Running the Frontend](#running-the-frontend)
- [API Endpoints](#api-endpoints)
- [Testing](#testing)
- [Screenshots](#screenshots)
- [Known Limitations](#known-limitations)
- [Future Improvements](#future-improvements)
- [License](#license)

---

## Overview

Traditional take-home interview tools ask the same fixed question bank to every candidate. This system instead builds the interview around **who the candidate actually is**:

1. A candidate uploads their resume.
2. The system extracts their real skills (Kafka, Redis, Spring Boot, etc.).
3. Those skills — combined with the selected role — are used to query a vector knowledge base via RAG.
4. Retrieved, grounded context is passed to an LLM (Gemini) to generate a specific, non-generic technical question.
5. The candidate answers; the answer is evaluated by the LLM against the same retrieved context.
6. After a fixed number of questions, the system produces a structured interview report: overall score, strengths, weaknesses, and a hire/consider/no-hire recommendation.

Every generated question is traceable back to the specific resume skill and knowledge-base chunk that produced it — nothing is a black box.

---

## Features

- **Resume parsing** — PDF text extraction, skill/email/phone extraction
- **Role-aware query building** — prioritizes retrieval queries based on the candidate's skills and the selected role
- **Retrieval-Augmented Generation (RAG)** — PDF ingestion → chunking → embeddings → ChromaDB vector search, with a calibrated relevance threshold so irrelevant chunks are filtered out rather than hallucinated around
- **LLM-powered question generation** — Gemini generates questions grounded in retrieved context, not generic templates
- **LLM-powered answer evaluation** — structured JSON scoring (0–10) with feedback, parsed reliably rather than via fragile string matching
- **Persistent interview sessions** — every question, answer, score, and final report is stored relationally
- **Automatic interview summary** — aggregate score, strengths/weaknesses breakdown, and hire recommendation generated once the interview ends
- **REST API** — FastAPI backend with full OpenAPI/Swagger documentation
- **React frontend** — resume upload, live interview Q&A loop, and a final report screen with a visual score gauge
- **Layered architecture** — API → Services → Repositories → Models, mirroring how a real backend team would structure this
- **Automated test suite** — unit tests per module plus integration tests proving the RAG, AI, database, and service layers work together end-to-end

---

## Complete System Flow

### Step-by-step walkthrough

**1. Resume upload**
The candidate uploads a PDF resume along with their name, email, phone, and target role through the React frontend. This hits `POST /resume/upload`.

**2. Resume parsing**
`ResumeParser` (backed by PyMuPDF) extracts the raw text, then keyword-matches it against a curated skill vocabulary to produce a structured profile: skills, email, phone. A `Candidate` and `Resume` row are created/updated in the database.

**3. Interview start**
The candidate selects a role and starts the interview via `POST /interview/start`. `InterviewService` creates an `InterviewSession` row and requests the first question.

**4. Query construction**
`QueryBuilder` takes the candidate's extracted skills and the selected role, and produces a prioritized list of search queries — skills relevant to the role (e.g., Kafka, Redis for a Backend Engineer) are tried first.

**5. Knowledge retrieval (RAG)**
Each query is embedded and searched against ChromaDB, which holds pre-ingested, chunked, embedded content from a reference knowledge base. Retrieval is relevance-thresholded: chunks below a calibrated similarity cutoff are discarded rather than passed through as noise. If no query finds relevant content, the system falls back to a broader role-level query so the pipeline never silently fails.

**6. Question generation**
The retrieved context, the candidate's skills, and the role are passed to Gemini via `QuestionGenerator`, which produces a specific, grounded interview question — not a generic templated one. The question, along with the skill and context chunk that produced it, is saved to the `Question` table for full traceability.

**7. Candidate answers**
The question is displayed in the React UI. The candidate types an answer and submits it via `POST /interview/answer`.

**8. Answer evaluation**
`AnswerEvaluator` sends the question, the same retrieved context, and the candidate's answer to Gemini, which returns a structured JSON score (0–10) and feedback. This is saved to the `Answer` table.

**9. Loop or complete**
If the session hasn't reached the fixed question count, steps 4–8 repeat for the next question (excluding already-covered skills where possible). Once the final question is answered, `SummaryService` is triggered automatically.

**10. Summary generation**
`SummaryService` aggregates all scores in the session into an overall score, counts strong/weak answers, and produces a Hire / Consider / No Hire recommendation. This is persisted onto the `InterviewSession` row.

**11. Final report**
The React frontend displays the final report: a visual score gauge, the recommendation badge, and a strengths/weaknesses breakdown. The same report can also be re-fetched at any time via `GET /interview/{session_id}/result`.

### Flow diagram

```
Candidate Uploads Resume
            │
            ▼
   Resume Parser (extract text, skills, email, phone)
            │
            ▼
   Store Candidate + Resume in Database
            │
            ▼
   Candidate Selects Role
            │
            ▼
   Query Builder (resume skills + role → prioritized search queries)
            │
            ▼
   RAG Retrieval (ChromaDB similarity search, relevance-thresholded)
            │
            ▼
   Question Generator (Gemini + retrieved context + resume skills)
            │
            ▼
   Candidate Answers (via React UI)
            │
            ▼
   Answer Evaluator (Gemini scores + gives feedback, grounded in same context)
            │
            ▼
   Store Question + Answer + Score
            │
            ▼
   Repeat for N Questions
            │
            ▼
   Summary Service (aggregate score, strengths, weaknesses, recommendation)
            │
            ▼
   Final Interview Report
```

---

## Architecture

The codebase follows a strict layered architecture, deliberately mirrored between backend and frontend:

**Backend:** `API → Services → Repositories → Models → Database`
**Frontend:** `Pages → Components → Services → Axios → FastAPI`

```
┌──────────────────────────────────────────────────────────────────────┐
│                          REACT FRONTEND                              │
│   Home (Resume Upload)  →  Interview (Q&A Loop)  →  Result (Report)  │
└───────────────────────────────┬────────────────────────────────────┘
                                 │ REST (axios)
┌───────────────────────────────▼────────────────────────────────────┐
│                          FASTAPI ROUTES                              │
│     /resume/upload   /interview/start   /interview/answer            │
│                      /interview/{id}/result                          │
└───────────────────────────────┬────────────────────────────────────┘
                                 │
┌───────────────────────────────▼────────────────────────────────────┐
│                          SERVICE LAYER                               │
│   ResumeService   QuestionService   InterviewService   SummaryService│
└───────┬───────────────┬───────────────┬───────────────┬────────────┘
        │               │               │               │
┌───────▼──────┐ ┌───────▼──────┐ ┌──────▼───────┐ ┌─────▼────────┐
│ Resume       │ │ RAG Pipeline │ │ AI Layer     │ │ Repositories │
│ Parser       │ │ (Chroma DB)  │ │ (Gemini API) │ │ (SQLAlchemy) │
└──────────────┘ └──────────────┘ └──────────────┘ └──────┬───────┘
                                                            │
                                                    ┌───────▼───────┐
                                                    │   SQLite DB    │
                                                    │ Candidate      │
                                                    │ Resume         │
                                                    │ InterviewSession│
                                                    │ Question       │
                                                    │ Answer         │
                                                    └────────────────┘
```

This separation means:
- API routes are thin — they only parse requests and call a service.
- Business logic lives entirely in `services/`.
- Database access is isolated in `repositories/` — nothing outside that layer writes raw SQLAlchemy queries.
- The RAG engine, resume parser, and AI layer are all independently testable modules with no knowledge of the database or HTTP layer.

---

## Tech Stack

**Backend**
- Python 3.12, FastAPI, Uvicorn
- SQLAlchemy (SQLite for local dev; swappable to PostgreSQL/MySQL via `DATABASE_URL`)
- ChromaDB (vector database)
- `sentence-transformers` (`all-MiniLM-L6-v2`) for embeddings
- Google Gemini API (`google-genai`) for question generation and answer evaluation
- PyMuPDF (PDF text extraction)
- LangChain text splitters (chunking)
- pytest (testing)

**Frontend**
- React 18 (Vite)
- React Router
- Axios
- lucide-react (icons)

**Infra / Tooling**
- python-dotenv for configuration

---

## Project Structure

```
ai-interview-system/
├── backend/
│   └── app/
│       ├── ai/                  # Gemini client, question generator, answer evaluator
│       ├── api/                 # FastAPI route handlers (thin)
│       ├── database/            # SQLAlchemy base + session management
│       ├── models/               # Candidate, Resume, InterviewSession, Question, Answer
│       ├── prompts/              # Externalized LLM prompt templates
│       ├── rag/                  # loader, chunker, embeddings, vector_store, retriever, pipeline
│       ├── repositories/         # Thin CRUD layer, one per model
│       ├── resume/               # Resume parser, query builder
│       ├── schemas/              # Pydantic request/response models
│       ├── services/             # Business logic orchestration
│       ├── config.py
│       └── main.py               # FastAPI app entrypoint
├── frontend/
│   └── src/
│       ├── components/           # PipelineStepper, ResumeForm, QuestionBox, AnswerForm, ResultSummary
│       ├── pages/                 # Home, Interview, Result
│       ├── services/              # interviewService.js (Axios calls)
│       ├── App.jsx / main.jsx
│       └── App.css / index.css
├── knowledge_base/
│   ├── books/                    # Source PDFs for RAG ingestion
│   └── vector_db/                # Persisted ChromaDB storage
├── tests/                        # Unit + integration tests (pytest)
├── uploads/resumes/               # Uploaded resume storage
├── requirements.txt
├── pytest.ini
└── README.md
```

---

## Installation

### Prerequisites
- Python 3.12+
- Node.js 18+
- A Google Gemini API key ([aistudio.google.com/apikey](https://aistudio.google.com/apikey))

### Backend setup

```bash
git clone https://github.com/<your-username>/ai-interview-system.git
cd ai-interview-system

python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=sqlite:///./interview.db
```

### Frontend setup

```bash
cd frontend
npm install
```

---

## Running the Backend

```bash
# from the project root, with venv activated
uvicorn backend.app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`, with interactive Swagger documentation at `http://127.0.0.1:8000/docs`.

On first run, tables are created automatically via SQLAlchemy's `Base.metadata.create_all()`.

---

## Running the Frontend

```bash
cd frontend
npm run dev
```

The app will be available at `http://localhost:5173`. Make sure the backend is running first — the frontend expects the API at `http://127.0.0.1:8000`.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/resume/upload` | Upload a resume PDF (multipart/form-data), returns extracted skills and candidate/resume IDs |
| `POST` | `/interview/start` | Start a new interview session for a candidate + role, returns the first question |
| `POST` | `/interview/answer` | Submit an answer; returns score, feedback, and either the next question or the final report |
| `GET` | `/interview/{session_id}/result` | Fetch the final report for a completed session |
| `GET` | `/health` | Basic health check |

Full request/response schemas are available in the Swagger UI at `/docs`.

---

## Testing

The project has unit tests for every module (RAG engine, resume parser, query builder, AI layer, models, repositories) plus integration tests proving the full pipeline works end-to-end — from resume upload through to a generated interview summary.

```bash
pytest -v
```

Run a specific layer:

```bash
pytest tests/test_pipeline.py -v -s              # RAG engine
pytest tests/test_services_integration.py -v -s   # Full service-layer flow
```

Note: several tests (RAG ingestion, live Gemini calls) make real API calls and load a local embedding model, so they take longer than typical unit tests (20–60+ seconds each).

---

## Screenshots

*(Add screenshots here before submitting — see checklist below)*

- [ ] Home page — resume upload + role selection
- [ ] Interview page — live question and answer flow
- [ ] Result page — final score, recommendation, and summary

---

## Known Limitations

- **Knowledge base scope:** the RAG knowledge base currently ingests a single machine learning textbook. For backend-focused roles, retrieval sometimes falls back to a generic "core concepts" query when a skill-specific query (e.g., "Kafka") doesn't find a relevant chunk in that book. Expanding the knowledge base with backend/systems-specific material (Kafka, Redis, Spring Boot, distributed systems documentation) would directly improve question relevance.
- **Fixed question count:** interviews are hardcoded to 5 questions rather than being configurable per session.
- **Topic exhaustion on thin resumes:** if a candidate's resume has fewer distinct skills than the number of questions, topics may repeat after all skills have been covered once.
- **No authentication:** the API has no auth layer; any client can create candidates and sessions. Acceptable for a demo/portfolio project, not for production use.
- **SQLite for persistence:** sufficient for local development and demonstration; a production deployment would use PostgreSQL (the codebase already reads `DATABASE_URL` generically, so this is a config change, not a code change).
- **No containerization yet:** the project currently runs via a local Python virtual environment and `npm run dev`. Containerizing the backend and frontend is a planned follow-up, not part of this submission.

---

## Future Improvements

- Containerize the backend and frontend for one-command startup
- Expand the RAG knowledge base with role-specific technical documentation
- Configurable interview length
- JWT-based authentication
- Deploy backend + frontend to a hosted environment
- Adaptive question difficulty based on running candidate performance
- Migrate from SQLite to PostgreSQL for a production-representative data layer

---

## License

MIT License — see [LICENSE](LICENSE) for details.
