from datetime import datetime

from pydantic import BaseModel


class DocumentUploadOut(BaseModel):
    id: int
    file_name: str
    subject_id: int
    document_type: str
    status: str
    uploaded_at: datetime


class DocumentOut(BaseModel):
    id: int
    file_name: str
    file_type: str
    subject_id: int
    document_type: str
    status: str
    page_count: int | None = None
    chunk_count: int = 0
    error_message: str | None = None
    uploaded_at: datetime


class PaginatedDocuments(BaseModel):
    items: list[DocumentOut]
    page: int
    page_size: int
    total: int
