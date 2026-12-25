from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class QuestionCreateRequest(BaseModel):
    subject_id: int
    question: str = Field(min_length=1, max_length=1000)
    answer_format: Literal["brief", "detailed"] = "detailed"


class CitationOut(BaseModel):
    document_id: int | None = None
    document_name: str
    document_type: str
    page_start: int | None = None
    page_end: int | None = None
    line_start: int | None = None
    line_end: int | None = None
    excerpt: str


class QuestionOut(BaseModel):
    id: int
    subject_id: int
    question: str
    answer_format: str
    status: Literal["answered", "not_found"]
    answer: str | None = None
    citations: list[CitationOut]
    created_at: datetime


class PaginatedQuestions(BaseModel):
    items: list[QuestionOut]
    page: int
    page_size: int
    total: int
