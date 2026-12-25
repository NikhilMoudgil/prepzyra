# Prepzyra Backend (FastAPI)

Python + FastAPI backend for Prepzyra, providing authentication, profile management, subjects, document upload/processing, grounded RAG Q&A, and dashboard summary APIs.

## Setup & Run Locally

1. Create and activate a virtual environment:
   ```bash
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Configure environment variables (copy `.env.example` to `.env` and fill in your values — **never commit `.env`**):
   ```bash
   cp .env.example .env
   ```
3. Start the FastAPI server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
4. Open interactive API docs at `http://localhost:8000/docs`.

## Environment Variables (`.env.example`)

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL / Supabase URI (`postgresql://...` auto-maps to `postgresql+psycopg://`) | Local SQLite (`prepzyra.db`) |
| `SECRET_KEY` | Secret key for signing Prepzyra JWT tokens | Dev fallback |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID for `/api/v1/auth/google` | `""` |
| `SUPABASE_URL` | Supabase project URL for Auth fallback & Storage | `""` |
| `SUPABASE_ANON_KEY` | Supabase publishable/anon key | `""` |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key (optional, for Storage uploads) | `""` |
| `SUPABASE_STORAGE_BUCKET` | Supabase Storage bucket name | `documents` |
| `GEMINI_API_KEY` | Google Gemini API key for LLM synthesis (optional) | `""` |
| `OPENAI_API_KEY` | OpenAI API key for LLM synthesis (optional) | `""` |

## Implemented Endpoints

- `GET /health` — Health check (`{"status": "healthy"}`)
- **Auth (`/api/v1/auth`)**: `POST /register`, `POST /login`, `POST /google`
- **Profile (`/api/v1/me`)**: `GET`, `PATCH`
- **Subjects (`/api/v1/subjects`)**: `GET`, `POST`, `GET /{subject_id}`, `PATCH /{subject_id}`, `DELETE /{subject_id}`
- **Documents (`/api/v1/documents`)**: `POST` (202 + background chunking), `GET`, `GET /{document_id}`, `GET /{document_id}/file`, `DELETE /{document_id}`
- **Questions / RAG Q&A (`/api/v1/questions`)**: `POST`, `GET`
- **Dashboard (`/api/v1/dashboard`)**: `GET /summary`

## Document & RAG Flow

1. `POST /api/v1/documents` saves the uploaded file and queues `process_document_job` in `BackgroundTasks`.
2. `app/services/document_processor.py` extracts text (via `pipeline.extract.extract_pdf` + `rag.chunk.chunk_pages` for PDFs, or line-based chunking for TXT) and stores `DocumentChunk` rows, updating `status` from `queued` → `processing` → `ready` (or `failed`).
3. `POST /api/v1/questions` calls `app/services/qa.py`, which validates `ready` materials (`409 no_ready_materials` if none), retrieves top matching chunks (`TODO`: swap keyword/TF-IDF scoring for `pgvector` cosine similarity once embeddings are populated), calls `llm.client.generate_grounded_answer` (`502 llm_bad_response` / `503 llm_unavailable` on upstream failures, or extractive grounded fallback when no API key is set), and returns `QuestionOut` with `citations` and `<=300` char `excerpt`s.

## Running Tests

```bash
PYTHONPATH=backend backend/.venv/bin/pytest -v backend/tests
```
