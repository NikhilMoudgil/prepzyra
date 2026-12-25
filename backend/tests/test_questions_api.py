from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="prepzyra_qa_test_"))
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP / 'qa_test.db'}"
os.environ["UPLOAD_DIR"] = str(_TMP / "uploads")
os.environ["SECRET_KEY"] = "test-secret-key"

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services import qa as qa_service  # noqa: E402
from llm.client import LLMServiceError  # noqa: E402

client = TestClient(app)


def _auth_headers(email: str) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Khushbu", "email": email, "password": "password123"},
    )
    assert resp.status_code == 200, resp.text
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_questions_rag_and_error_codes(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    headers = _auth_headers("qa_student@example.com")
    subj = client.post("/api/v1/subjects", headers=headers, json={"name": "Algorithms"})
    assert subj.status_code == 201
    subject_id = subj.json()["id"]

    # 409 when subject has no ready materials
    no_mat = client.post(
        "/api/v1/questions",
        headers=headers,
        json={"subject_id": subject_id, "question": "Explain merge sort", "answer_format": "brief"},
    )
    assert no_mat.status_code == 409
    assert no_mat.json()["detail"]["code"] == "no_ready_materials"

    # 422 on whitespace-only question
    empty_q = client.post(
        "/api/v1/questions",
        headers=headers,
        json={"subject_id": subject_id, "question": "   ", "answer_format": "brief"},
    )
    assert empty_q.status_code == 422

    # Upload TXT notes (processed in BackgroundTasks -> status ready)
    up = client.post(
        "/api/v1/documents",
        headers=headers,
        data={"subject_id": str(subject_id), "document_type": "notes"},
        files={
            "file": (
                "algo_notes.txt",
                b"Merge sort is a divide and conquer sorting algorithm with O(n log n) time complexity.\n",
                "text/plain",
            )
        },
    )
    assert up.status_code == 202
    doc_id = up.json()["id"]
    assert client.get(f"/api/v1/documents/{doc_id}", headers=headers).json()["status"] == "ready"

    # 200 answered with citations and <=300 char excerpt
    answered = client.post(
        "/api/v1/questions",
        headers=headers,
        json={"subject_id": subject_id, "question": "Explain merge sort", "answer_format": "brief"},
    )
    assert answered.status_code == 200
    body = answered.json()
    assert body["status"] == "answered"
    assert len(body["citations"]) == 1
    assert body["citations"][0]["document_name"] == "algo_notes.txt"
    assert len(body["citations"][0]["excerpt"]) <= 300

    # 200 not_found when question is unrelated
    not_found = client.post(
        "/api/v1/questions",
        headers=headers,
        json={"subject_id": subject_id, "question": "Explain quantum gravity", "answer_format": "brief"},
    )
    assert not_found.status_code == 200
    assert not_found.json()["status"] == "not_found"
    assert not_found.json()["citations"] == []

    # History endpoint
    history = client.get(f"/api/v1/questions?subject_id={subject_id}", headers=headers)
    assert history.status_code == 200
    assert history.json()["total"] == 2

    # 502 and 503 propagation from LLM layer
    def _raise_502(*args, **kwargs):
        raise LLMServiceError(502, "llm_bad_response", "Upstream error")

    monkeypatch.setattr(qa_service, "generate_grounded_answer", _raise_502)
    err_502 = client.post(
        "/api/v1/questions",
        headers=headers,
        json={"subject_id": subject_id, "question": "Explain merge sort", "answer_format": "brief"},
    )
    assert err_502.status_code == 502
    assert err_502.json()["detail"]["code"] == "llm_bad_response"

    def _raise_503(*args, **kwargs):
        raise LLMServiceError(503, "llm_unavailable", "Upstream down")

    monkeypatch.setattr(qa_service, "generate_grounded_answer", _raise_503)
    err_503 = client.post(
        "/api/v1/questions",
        headers=headers,
        json={"subject_id": subject_id, "question": "Explain merge sort", "answer_format": "brief"},
    )
    assert err_503.status_code == 503
    assert err_503.json()["detail"]["code"] == "llm_unavailable"


def test_pdf_upload_rag_with_page_citations(monkeypatch) -> None:
    import pymupdf

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    headers = _auth_headers("pdf_rag@example.com")
    subj = client.post("/api/v1/subjects", headers=headers, json={"name": "Networks"})
    assert subj.status_code == 201
    subject_id = subj.json()["id"]

    pdf_doc = pymupdf.open()
    page1 = pdf_doc.new_page()
    page1.insert_text((72, 72), "Introduction to Computer Networks and OSI layers.")
    page2 = pdf_doc.new_page()
    page2.insert_text((72, 72), "TCP three-way handshake uses SYN, SYN-ACK, and ACK packets.")
    pdf_bytes = pdf_doc.tobytes()
    pdf_doc.close()

    up = client.post(
        "/api/v1/documents",
        headers=headers,
        data={"subject_id": str(subject_id), "document_type": "notes"},
        files={"file": ("networks.pdf", pdf_bytes, "application/pdf")},
    )
    assert up.status_code == 202
    doc_id = up.json()["id"]

    doc_info = client.get(f"/api/v1/documents/{doc_id}", headers=headers).json()
    assert doc_info["status"] == "ready"
    assert doc_info["page_count"] == 2
    assert doc_info["chunk_count"] >= 2

    qa_resp = client.post(
        "/api/v1/questions",
        headers=headers,
        json={"subject_id": subject_id, "question": "Explain TCP handshake", "answer_format": "brief"},
    )
    assert qa_resp.status_code == 200
    body = qa_resp.json()
    assert body["status"] == "answered"
    assert "SYN" in body["answer"]
    assert body["citations"][0]["page_start"] == 2
    assert body["citations"][0]["page_end"] == 2
