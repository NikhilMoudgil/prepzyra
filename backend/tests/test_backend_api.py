import os
import tempfile
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="prepzyra_khusbhu_test_"))
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP / 'test.db'}"
os.environ["UPLOAD_DIR"] = str(_TMP / "uploads")
os.environ["SECRET_KEY"] = "test-secret-key"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)


def _register_and_headers(email: str) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Khushbu", "email": email, "password": "password123"},
    )
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_khusbhu_backend_apis() -> None:
    # Health
    assert client.get("/health").json() == {"status": "healthy"}

    # Auth & Profile
    headers = _register_and_headers("khushbu@example.com")
    me = client.get("/api/v1/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "khushbu@example.com"

    updated = client.patch(
        "/api/v1/me",
        headers=headers,
        json={"college": "ABC Engineering", "branch": "CSE", "semester": 5},
    )
    assert updated.status_code == 200
    assert updated.json()["semester"] == 5

    # Subjects CRUD + ownership isolation
    subj = client.post("/api/v1/subjects", headers=headers, json={"name": "Operating Systems"})
    assert subj.status_code == 201
    subject_id = subj.json()["id"]

    other_headers = _register_and_headers("other@example.com")
    assert client.get(f"/api/v1/subjects/{subject_id}", headers=other_headers).status_code == 404

    listed = client.get("/api/v1/subjects", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["total"] == 1

    renamed = client.patch(
        f"/api/v1/subjects/{subject_id}",
        headers=headers,
        json={"name": "OS Concepts"},
    )
    assert renamed.status_code == 200
    assert renamed.json()["name"] == "OS Concepts"

    # Documents upload, list, get, download, delete
    up = client.post(
        "/api/v1/documents",
        headers=headers,
        data={"subject_id": str(subject_id), "document_type": "notes"},
        files={"file": ("os_notes.txt", b"Process scheduling and deadlocks", "text/plain")},
    )
    assert up.status_code == 202
    doc_id = up.json()["id"]

    docs = client.get("/api/v1/documents", headers=headers)
    assert docs.status_code == 200
    assert docs.json()["total"] == 1

    dl = client.get(f"/api/v1/documents/{doc_id}/file", headers=headers)
    assert dl.status_code == 200
    assert b"Process scheduling" in dl.content

    # Dashboard summary
    dash = client.get("/api/v1/dashboard/summary", headers=headers)
    assert dash.status_code == 200
    assert dash.json()["counts"]["subjects"] == 1
    assert len(dash.json()["recent_activity"]) == 1

    # Cleanup
    assert client.delete(f"/api/v1/documents/{doc_id}", headers=headers).status_code == 204
    assert client.delete(f"/api/v1/subjects/{subject_id}", headers=headers).status_code == 204


def test_supabase_url_normalization_and_auth_fallback(monkeypatch) -> None:
    from app.core import security
    from app.core.database import normalize_database_url

    assert (
        normalize_database_url("postgresql://postgres:pw@db.ref.supabase.co:5432/postgres")
        == "postgresql+psycopg://postgres:pw@db.ref.supabase.co:5432/postgres"
    )
    assert (
        normalize_database_url("postgres://user:pw@host:5432/db")
        == "postgresql+psycopg://user:pw@host:5432/db"
    )

    monkeypatch.setattr(security, "is_supabase_configured", lambda: True)
    monkeypatch.setattr(
        security,
        "verify_supabase_token",
        lambda token: {"email": "sb_student@example.com", "name": "SB Student"}
        if token == "sb-valid-token"
        else None,
    )

    resp = client.get(
        "/api/v1/me",
        headers={"Authorization": "Bearer sb-valid-token"},
    )
    assert resp.status_code == 200
    assert resp.json()["email"] == "sb_student@example.com"
    assert resp.json()["name"] == "SB Student"
