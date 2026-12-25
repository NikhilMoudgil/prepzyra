"""LLM integration for grounded academic Q&A responses."""

from __future__ import annotations

import os
import re
from typing import Sequence

import requests


class LLMServiceError(Exception):
    """Raised when an upstream LLM provider fails or is unreachable."""

    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


def _build_prompt(
    question: str,
    answer_format: str,
    chunks: Sequence[dict],
) -> str:
    context_lines = []
    for idx, chunk in enumerate(chunks, start=1):
        location = (
            f"page {chunk['page_start']}"
            if chunk.get("page_start") is not None
            else f"lines {chunk.get('line_start')}-{chunk.get('line_end')}"
        )
        context_lines.append(
            f"[{idx}] ({chunk['document_name']}, {location}): {chunk['content']}"
        )

    style = (
        "Provide a concise 2-4 sentence summary."
        if answer_format == "brief"
        else "Provide a clear, structured, exam-ready explanation."
    )
    return (
        f"Question: {question}\n"
        f"Format: {style}\n"
        "Answer strictly from the provided source excerpts. Do not invent facts.\n\n"
        "Sources:\n" + "\n\n".join(context_lines)
    )


def _call_gemini(prompt: str, api_key: str) -> str:
    model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip() or "gemini-3.8-flash"
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    try:
        resp = requests.post(
            url,
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=20,
        )
    except requests.RequestException as exc:
        raise LLMServiceError(
            503, "llm_unavailable", "Gemini service is temporarily unreachable."
        ) from exc

    if resp.status_code >= 500 or resp.status_code == 429:
        raise LLMServiceError(
            503, "llm_unavailable", "Gemini service is temporarily unavailable."
        )
    if resp.status_code != 200:
        raise LLMServiceError(
            502, "llm_bad_response", "Upstream Gemini API returned an error."
        )

    try:
        text = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise LLMServiceError(
            502, "llm_bad_response", "Invalid response structure from Gemini API."
        ) from exc

    if not text:
        raise LLMServiceError(
            502, "llm_bad_response", "Gemini API returned an empty answer."
        )
    return text


def _call_openai(prompt: str, api_key: str) -> str:
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are Prepzyra, an academic assistant. Answer strictly "
                            "using the provided context excerpts."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.2,
            },
            timeout=20,
        )
    except requests.RequestException as exc:
        raise LLMServiceError(
            503, "llm_unavailable", "OpenAI service is temporarily unreachable."
        ) from exc

    if resp.status_code >= 500 or resp.status_code == 429:
        raise LLMServiceError(
            503, "llm_unavailable", "OpenAI service is temporarily unavailable."
        )
    if resp.status_code != 200:
        raise LLMServiceError(
            502, "llm_bad_response", "Upstream OpenAI API returned an error."
        )

    try:
        text = resp.json()["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise LLMServiceError(
            502, "llm_bad_response", "Invalid response structure from OpenAI API."
        ) from exc

    if not text:
        raise LLMServiceError(
            502, "llm_bad_response", "OpenAI API returned an empty answer."
        )
    return text


def generate_grounded_answer(
    question: str,
    answer_format: str,
    chunks: Sequence[dict],
) -> str:
    """Generate a grounded answer from retrieved chunks.

    Uses GEMINI_API_KEY or OPENAI_API_KEY when set; otherwise falls back to
    deterministic extractive synthesis so local development works without keys.
    """
    if not chunks:
        return ""

    prompt = _build_prompt(question, answer_format, chunks)
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()

    if gemini_key:
        return _call_gemini(prompt, gemini_key)
    if openai_key:
        return _call_openai(prompt, openai_key)

    # TODO: Set GEMINI_API_KEY or OPENAI_API_KEY in .env for full LLM synthesis.
    if answer_format == "brief":
        first_text = chunks[0]["content"].strip()
        sentences = re.split(r"(?<=[.!?])\s+", first_text)
        return " ".join(sentences[:2]).strip()[:500]

    sections = [
        f"From {c['document_name']}: {c['content'].strip()}"
        for c in chunks[:3]
    ]
    return "Based on your uploaded study materials:\n\n" + "\n\n".join(sections)
