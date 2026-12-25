from __future__ import annotations

import sys
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.chunk import DocumentChunk
from app.models.document import Document

# Ensure repo root (containing pipeline/ and rag/) is importable when running from backend/.
_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

CHUNK_SIZE = 800


def _chunk_txt_lines(text: str) -> list[dict]:
    lines = text.splitlines()
    chunks: list[dict] = []
    buf: list[str] = []
    buf_len = 0
    start_line = 1

    for idx, line in enumerate(lines, start=1):
        if buf and buf_len + len(line) + 1 > CHUNK_SIZE:
            content = "\n".join(buf).strip()
            if content:
                chunks.append(
                    {
                        "chunk_index": len(chunks),
                        "content": content,
                        "page_start": None,
                        "page_end": None,
                        "line_start": start_line,
                        "line_end": idx - 1,
                    }
                )
            buf = []
            buf_len = 0
            start_line = idx
        buf.append(line)
        buf_len += len(line) + 1

    if buf:
        content = "\n".join(buf).strip()
        if content:
            chunks.append(
                {
                    "chunk_index": len(chunks),
                    "content": content,
                    "page_start": None,
                    "page_end": None,
                    "line_start": start_line,
                    "line_end": len(lines),
                }
            )
    return chunks


def extract_and_chunk(file_path: Path, file_type: str) -> tuple[int, list[dict]]:
    """Extract text with page/line metadata and split into chunks."""
    ext = file_type.lower()

    if ext == "txt":
        text = file_path.read_text(encoding="utf-8", errors="replace")
        return 1, _chunk_txt_lines(text)

    if ext == "pdf":
        try:
            from pipeline.extract import extract_pdf
            from rag.chunk import chunk_pages

            pages = extract_pdf(str(file_path))
            chunks = chunk_pages(pages)
            return len(pages), [
                {
                    "chunk_index": c.chunk_index,
                    "content": c.content,
                    "page_start": c.page_start,
                    "page_end": c.page_end,
                    "line_start": None,
                    "line_end": None,
                }
                for c in chunks
            ]
        except ImportError:
            # Fallback if pymupdf is not installed in the local venv.
            return 1, [
                {
                    "chunk_index": 0,
                    "content": f"Uploaded PDF document: {file_path.name}. Install pymupdf for full PDF extraction.",
                    "page_start": 1,
                    "page_end": 1,
                    "line_start": None,
                    "line_end": None,
                }
            ]

    # Fallback placeholder for DOCX/JPG/PNG until full OCR/DOCX extractors are wired.
    return 1, [
        {
            "chunk_index": 0,
            "content": f"Uploaded {ext.upper()} document: {file_path.name}.",
            "page_start": 1,
            "page_end": 1,
            "line_start": None,
            "line_end": None,
        }
    ]


def process_document_job(document_id: int) -> None:
    """Background task: extract text, chunk it, and mark document ready."""
    db: Session = SessionLocal()
    try:
        doc = db.get(Document, document_id)
        if doc is None:
            return

        doc.status = "processing"
        doc.error_message = None
        db.commit()

        page_count, chunks = extract_and_chunk(Path(doc.storage_path), doc.file_type)

        db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).delete()
        for item in chunks:
            db.add(
                DocumentChunk(
                    document_id=doc.id,
                    subject_id=doc.subject_id,
                    chunk_index=item["chunk_index"],
                    content=item["content"],
                    page_start=item["page_start"],
                    page_end=item["page_end"],
                    line_start=item["line_start"],
                    line_end=item["line_end"],
                )
            )

        doc.page_count = page_count
        doc.chunk_count = len(chunks)
        doc.status = "ready"
        db.commit()
    except Exception as exc:
        db.rollback()
        doc = db.get(Document, document_id)
        if doc is not None:
            doc.status = "failed"
            doc.error_message = str(exc)
            db.commit()
    finally:
        db.close()
