from datetime import datetime

from pydantic import BaseModel, Field


class SubjectCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class SubjectUpdateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class SubjectOut(BaseModel):
    id: int
    name: str
    notes_count: int = 0
    pyq_count: int = 0
    created_at: datetime


class PaginatedSubjects(BaseModel):
    items: list[SubjectOut]
    page: int
    page_size: int
    total: int
