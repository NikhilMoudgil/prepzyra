import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    Response,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import MAX_UPLOAD_BYTES, UPLOAD_DIR
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.document import Document
from app.models.user import User
from app.routers.subjects import get_owned_subject
from app.schemas.document import DocumentOut, DocumentUploadOut, PaginatedDocuments
from app.services.document_processor import process_document_job

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "jpg", "png"}

router = APIRouter(prefix="/api/v1/documents", tags=["Documents"])


def _to_doc_out(doc: Document) -> DocumentOut:
    return DocumentOut(
        id=doc.id,
        file_name=doc.file_name,
        file_type=doc.file_type,
        subject_id=doc.subject_id,
        document_type=doc.document_type,
        status=doc.status,
        page_count=doc.page_count,
        chunk_count=doc.chunk_count,
        error_message=doc.error_message,
        uploaded_at=doc.uploaded_at,
    )


def _get_owned_document(db: Session, user_id: int, document_id: int) -> Document:
    doc = (
        db.query(Document)
        .filter(Document.id == document_id, Document.user_id == user_id)
        .first()
    )
    if doc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "document_not_found", "message": "Document not found."},
        )
    return doc


@router.post("", response_model=DocumentUploadOut, status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    subject_id: int = Form(...),
    document_type: str = Form(default="notes"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentUploadOut:
    subject = get_owned_subject(db, current_user.id, subject_id)

    if document_type not in {"notes", "pyq"}:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "validation_error",
                "message": "document_type must be 'notes' or 'pyq'.",
            },
        )

    original_name = Path(file.filename or "upload").name
    ext = Path(original_name).suffix.lstrip(".").lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail={
                "code": "unsupported_file_type",
                "message": "Allowed file types are PDF, DOCX, TXT, JPG, and PNG.",
            },
        )

    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail={
                "code": "file_too_large",
                "message": "This file is larger than the 20 MB limit.",
            },
        )

    user_dir = UPLOAD_DIR / str(current_user.id)
    user_dir.mkdir(parents=True, exist_ok=True)
    storage_path = user_dir / f"{uuid.uuid4().hex}_{original_name}"
    storage_path.write_bytes(content)

    doc = Document(
        user_id=current_user.id,
        subject_id=subject.id,
        file_name=original_name,
        file_type=ext,
        storage_path=str(storage_path),
        document_type=document_type,
        status="queued",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    background_tasks.add_task(process_document_job, doc.id)

    return DocumentUploadOut(
        id=doc.id,
        file_name=doc.file_name,
        subject_id=doc.subject_id,
        document_type=doc.document_type,
        status=doc.status,
        uploaded_at=doc.uploaded_at,
    )


@router.get("", response_model=PaginatedDocuments)
def list_documents(
    subject_id: int | None = Query(default=None),
    document_type: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedDocuments:
    query = db.query(Document).filter(Document.user_id == current_user.id)
    if subject_id is not None:
        query = query.filter(Document.subject_id == subject_id)
    if document_type is not None:
        query = query.filter(Document.document_type == document_type)

    total = query.count()
    items = (
        query.order_by(Document.uploaded_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PaginatedDocuments(
        items=[_to_doc_out(d) for d in items],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentOut:
    doc = _get_owned_document(db, current_user.id, document_id)
    return _to_doc_out(doc)


@router.get("/{document_id}/file")
def download_document_file(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    doc = _get_owned_document(db, current_user.id, document_id)
    file_path = Path(doc.storage_path)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "file_not_found", "message": "Stored file not found."},
        )
    return FileResponse(
        path=str(file_path),
        filename=doc.file_name,
        content_disposition_type="attachment",
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    doc = _get_owned_document(db, current_user.id, document_id)
    file_path = Path(doc.storage_path)
    db.delete(doc)
    db.commit()
    if file_path.exists():
        file_path.unlink(missing_ok=True)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
