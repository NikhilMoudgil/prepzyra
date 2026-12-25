from __future__ import annotations

import sys
from pathlib import Path

import pytest
import requests

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from llm.client import LLMServiceError, generate_grounded_answer  # noqa: E402

SAMPLE_CHUNKS = [
    {
        "document_name": "DSA_Notes.txt",
        "page_start": None,
        "line_start": 1,
        "line_end": 3,
        "content": "Binary search works on a sorted array by dividing the search interval in half.",
    }
]


def test_generate_grounded_answer_extractive_fallback(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    brief = generate_grounded_answer("What is binary search?", "brief", SAMPLE_CHUNKS)
    assert "Binary search" in brief

    detailed = generate_grounded_answer("What is binary search?", "detailed", SAMPLE_CHUNKS)
    assert "DSA_Notes.txt" in detailed


def test_generate_grounded_answer_503_on_network_error(monkeypatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    def _fail_post(*args, **kwargs):
        raise requests.ConnectionError("upstream unreachable")

    monkeypatch.setattr(requests, "post", _fail_post)

    with pytest.raises(LLMServiceError) as exc_info:
        generate_grounded_answer("Explain binary search", "brief", SAMPLE_CHUNKS)
    assert exc_info.value.status_code == 503
    assert exc_info.value.code == "llm_unavailable"


def test_generate_grounded_answer_502_on_bad_response(monkeypatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "fake-key")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    class _FakeResponse:
        status_code = 400

        def json(self):
            return {"error": "bad request"}

    monkeypatch.setattr(requests, "post", lambda *a, **kw: _FakeResponse())

    with pytest.raises(LLMServiceError) as exc_info:
        generate_grounded_answer("Explain binary search", "brief", SAMPLE_CHUNKS)
    assert exc_info.value.status_code == 502
    assert exc_info.value.code == "llm_bad_response"
