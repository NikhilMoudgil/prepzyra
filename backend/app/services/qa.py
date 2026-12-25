from __future__ import annotations

import math
import re
import sys
from collections import Counter
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.chunk import DocumentChunk
from app.models.document import Document
from app.models.question import Citation, Question
from app.routers.subjects import get_owned_subject

_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from llm.client import LLMServiceError, generate_grounded_answer  # noqa: E402

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "explain", "for", "from", "how", "in", "is", "it", "of", "on", "or",
    "please", "tell", "that", "the", "this", "to", "what", "when", "where",
    "which", "who", "why", "with", "write", "about", "define", "example",
}


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if len(t) > 1 and t not in _STOPWORDS]


def make_excerpt(text: str, max_len: int = 300) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max_len - 3].rstrip() + "..."


def retrieve_relevant_chunks(
    db: Session,
    subject_id: int,
    query: str,
    top_k: int = 4,
) -> list[dict]:
    """Retrieve and rank chunks from ready documents in a subject.

    TODO: Replace keyword/TF-IDF scoring with pgvector cosine similarity search
    once Postgres + pgvector embeddings are populated by the rag/ pipeline.
    """
    rows = (
        db.query(DocumentChunk, Document)
        .join(Document, DocumentChunk.document_id == Document.id)
        .filter(Document.subject_id == subject_id, Document.status == "ready")
        .all()
    )
    if not rows:
        return []

    query_tokens = _tokenize(query) or re.findall(r"[a-z0-9]+", query.lower())
    if not query_tokens:
        return []

    doc_freq: Counter[str] = Counter()
    chunk_tokens_list: list[list[str]] = []
    for chunk, _ in rows:
        toks = _tokenize(chunk.content)
        chunk_tokens_list.append(toks)
        for tok in set(toks):
            doc_freq[tok] += 1

    total_docs = len(rows)
    query_set = set(query_tokens)
    scored: list[tuple[float, DocumentChunk, Document]] = []

    for (chunk, doc), toks in zip(rows, chunk_tokens_list):
        if not toks:
            continue
        tf = Counter(toks)
        score = 0.0
        matched = 0
        for qt in query_set:
            if tf[qt] > 0:
                matched += 1
                idf = math.log((1 + total_docs) / (1 + doc_freq[qt])) + 1.0
                score += (1 + math.log(tf[qt])) * idf
        if matched == 0:
            continue
        score *= 1.0 + (matched / len(query_set))
        scored.append((score, chunk, doc))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "document_id": doc.id,
            "document_name": doc.file_name,
            "document_type": doc.document_type,
            "page_start": chunk.page_start,
            "page_end": chunk.page_end,
            "line_start": chunk.line_start,
            "line_end": chunk.line_end,
            "content": chunk.content,
            "excerpt": make_excerpt(chunk.content),
        }
        for _, chunk, doc in scored[:top_k]
    ]


def answer_question(
    db: Session,
    user_id: int,
    subject_id: int,
    question_text: str,
    answer_format: str,
) -> Question:
    """Run RAG retrieval and LLM synthesis for a user's question."""
    subject = get_owned_subject(db, user_id, subject_id)

    cleaned_question = question_text.strip()
    if not cleaned_question:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "validation_error", "message": "Question must not be empty."},
        )

    ready_count = (
        db.query(Document)
        .filter(Document.subject_id == subject.id, Document.status == "ready")
        .count()
    )
    if ready_count == 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": "no_ready_materials",
                "message": "This subject has no processed materials ready for Q&A yet.",
            },
        )

    retrieved = retrieve_relevant_chunks(db, subject.id, cleaned_question)
    if not retrieved:
        question = Question(
            user_id=user_id,
            subject_id=subject.id,
            question=cleaned_question,
            answer_format=answer_format,
            status="not_found",
            answer=None,
        )
        db.add(question)
        db.commit()
        db.refresh(question)
        return question

    try:
        answer_text = generate_grounded_answer(
            cleaned_question, answer_format, retrieved
        )
    except LLMServiceError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": exc.message},
        ) from exc

    question = Question(
        user_id=user_id,
        subject_id=subject.id,
        question=cleaned_question,
        answer_format=answer_format,
        status="answered",
        answer=answer_text,
    )
    db.add(question)
    db.flush()

    for item in retrieved:
        db.add(
            Citation(
                question_id=question.id,
                document_id=item["document_id"],
                document_name=item["document_name"],
                document_type=item["document_type"],
                page_start=item["page_start"],
                page_end=item["page_end"],
                line_start=item["line_start"],
                line_end=item["line_end"],
                excerpt=item["excerpt"],
            )
        )

    db.commit()
    db.refresh(question)
    return question
