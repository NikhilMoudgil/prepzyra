# 🎓 Prepzyra

**AI-Powered Academic Assistant & Exam Preparation Platform**

Prepzyra helps university students organize subjects, upload study materials and previous-year question papers (PYQs), and ask questions to get **source-grounded answers with exact page/line citations** — built with React, FastAPI, SQLAlchemy, PostgreSQL/Supabase, and a modular RAG + LLM pipeline.

---

## 💡 Key Features

- **Authentication & Student Profile:** Email/password registration & login, Google OAuth, Supabase Auth token support, and editable student academic profile (`college`, `branch`, `semester`).
- **Subject Management:** Create, rename, list, and delete semester subjects with notes and PYQ counts.
- **Study Material & PYQ Upload:** Upload PDF, DOCX, TXT, JPG, or PNG files (up to 20 MB) with background text extraction and chunking (`queued` → `processing` → `ready`).
- **Source-Grounded AI Q&A:** Ask brief or detailed questions scoped to a subject's processed materials, returning grounded answers with document citations and `<=300`-character source excerpts.
- **Dashboard Summary:** Live counts of subjects, study materials, and recent upload activity.
- **PYQ Analysis & Study Planner (UI + Roadmap):** Analyze exam trends and organize daily/weekly study schedules.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, Vite, React Router, Lucide Icons, `@react-oauth/google` |
| **Backend** | Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.x, Uvicorn |
| **Auth & Security** | JWT (`python-jose`), `passlib` (`bcrypt`), Google OAuth, Supabase Auth |
| **Database** | SQLite (local dev default) / PostgreSQL + `psycopg` (Supabase / Alembic) |
| **Document & RAG Pipeline** | PyMuPDF (`pymupdf`), page-aware & line-aware chunking, TF-IDF retrieval (`pgvector` ready) |
| **LLM Integration** | Google Gemini (`GEMINI_API_KEY`) / OpenAI (`OPENAI_API_KEY`) with extractive grounded fallback |
| **Testing** | Pytest, FastAPI `TestClient` |

---

## 📁 Monorepo Structure

```text
prepzyra/
├── backend/                  # FastAPI application (Khushbu)
│   ├── app/
│   │   ├── core/             # Config, DB engine, JWT/Supabase security, Supabase client
│   │   ├── models/           # SQLAlchemy ORM models (User, Subject, Document, DocumentChunk, Question, Citation)
│   │   ├── routers/          # API routes (auth, me, subjects, documents, questions, dashboard)
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── services/         # Document processing & RAG QA orchestration
│   │   └── main.py           # FastAPI app entrypoint & CORS setup
│   ├── tests/                # Pytest API & LLM unit tests
│   ├── .env.example          # Backend environment variable template
│   ├── README.md             # Backend-specific documentation
│   └── requirements.txt      # Backend Python dependencies
├── frontend/                 # React + Vite web application
│   ├── src/
│   │   ├── components/       # Reusable UI components (SideBar, etc.)
│   │   ├── lib/              # Auth & API helpers
│   │   ├── pages/            # Landing, Auth, Dashboard, MySubjects, Upload, AIAssistant, PYQAnalysis, StudyPlan, Settings
│   │   └── main.jsx          # App entrypoint
│   └── package.json
├── llm/                      # LLM prompt building & provider client (Gemini / OpenAI)
├── pipeline/                 # PDF text extraction with 1-based page numbers
├── rag/                      # Page-aware text chunking for retrieval
├── db/                       # Alembic migrations & PostgreSQL schema
├── docs/
│   └── api-contract.md       # REST API contract & error codes
├── .env.example              # Root environment variable template
├── CONTRIBUTING.md           # Contribution guidelines
└── README.md                 # Project overview (this file)
```

---

## 🏗️ Architecture

```text
  React Frontend (Vite :5173)
           │  HTTP / JSON + Bearer JWT
           ▼
  FastAPI Backend (:8000)
     ├── /api/v1/auth       ──► JWT / Google OAuth / Supabase Auth
     ├── /api/v1/me         ──► Student Profile
     ├── /api/v1/subjects   ──► Subject CRUD
     ├── /api/v1/documents  ──► Upload ──► pipeline/extract.py + rag/chunk.py ──► document_chunks
     ├── /api/v1/questions  ──► RAG Retrieval ──► llm/client.py (Gemini/OpenAI) ──► Grounded Answer + Citations
     └── /api/v1/dashboard  ──► Summary & Recent Activity
           │
           ▼
  SQLite (local) / PostgreSQL + Supabase
```

---

## 🚀 Getting Started

### 1. Backend Setup (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` as needed (leave `DATABASE_URL` empty to use local SQLite, or paste your Supabase PostgreSQL URI; optionally set `GEMINI_API_KEY` or `OPENAI_API_KEY` for LLM synthesis). **Never commit `.env`.**

Start the backend server:
```bash
uvicorn app.main:app --reload --port 8000
```
- Interactive Swagger docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

### 2. Frontend Setup (React + Vite)

In a separate terminal:
```bash
cd frontend
npm install
npm run dev
```
- App URL: `http://localhost:5173`
- Set `VITE_API_URL=http://localhost:8000` in `frontend/.env.local` for local development.

---

## 🧪 Running Tests

From the `prepzyra` root directory:

```bash
# Syntax check
backend/.venv/bin/python -m py_compile llm/*.py backend/app/*.py backend/app/*/*.py backend/tests/*.py

# Run all backend & LLM tests
PYTHONPATH=backend backend/.venv/bin/pytest -v backend/tests
```

---

## 📡 API Endpoints Summary

Full request/response schemas and error codes are documented in [docs/api-contract.md](docs/api-contract.md).

| Area | Endpoints |
|---|---|
| **Health** | `GET /health` |
| **Auth** | `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `POST /api/v1/auth/google` |
| **Profile** | `GET /api/v1/me`, `PATCH /api/v1/me` |
| **Subjects** | `GET / POST /api/v1/subjects`, `GET / PATCH / DELETE /api/v1/subjects/{subject_id}` |
| **Documents** | `POST / GET /api/v1/documents`, `GET / DELETE /api/v1/documents/{document_id}`, `GET /api/v1/documents/{document_id}/file` |
| **Q&A (RAG)** | `POST / GET /api/v1/questions` |
| **Dashboard** | `GET /api/v1/dashboard/summary` |

---

## 👥 Project Team & Module Ownership

| Member | Module / Responsibility |
|---|---|
| **Nikhil** | Team Lead, RAG Implementation, Embeddings & Vector Search (`rag/`) |
| **Aditya** | AI API Integration, Prompt Engineering & Chatbot Responses (`llm/`) |
| **Khushbu** | Python Backend, FastAPI & Core API Development (`backend/`) |
| **Shivani** | Frontend Development (`frontend/`) |
| **Manan** | Database Management — PostgreSQL, SQL & Alembic (`db/`) |
| **Anish** | Document Processing & PYQ Analysis (`pipeline/`) |

---

## 🔀 Development Workflow

- `main` — Stable, reviewed project code.
- `develop` — Integration branch for completed features.
- Feature/personal branches (e.g., `feature/*`, `fix/*`) — Submit changes via Pull Requests; never commit `.env` or secret keys.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before contributing.
