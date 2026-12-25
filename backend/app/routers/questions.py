from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.question import Question
from app.models.user import User
from app.schemas.question import (
    CitationOut,
    PaginatedQuestions,
    QuestionCreateRequest,
    QuestionOut,
)
from app.services.qa import answer_question

router = APIRouter(prefix="/api/v1/questions", tags=["Questions"])


def _to_question_out(q: Question) -> QuestionOut:
    return QuestionOut(
        id=q.id,
        subject_id=q.subject_id,
        question=q.question,
        answer_format=q.answer_format,
        status=q.status,
        answer=q.answer,
        citations=[
            CitationOut(
                document_id=c.document_id,
                document_name=c.document_name,
                document_type=c.document_type,
                page_start=c.page_start,
                page_end=c.page_end,
                line_start=c.line_start,
                line_end=c.line_end,
                excerpt=c.excerpt,
            )
            for c in q.citations
        ],
        created_at=q.created_at,
    )


@router.post("", response_model=QuestionOut)
def ask_question(
    payload: QuestionCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> QuestionOut:
    question = answer_question(
        db=db,
        user_id=current_user.id,
        subject_id=payload.subject_id,
        question_text=payload.question,
        answer_format=payload.answer_format,
    )
    return _to_question_out(question)


@router.get("", response_model=PaginatedQuestions)
def list_questions(
    subject_id: int | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedQuestions:
    query = db.query(Question).filter(Question.user_id == current_user.id)
    if subject_id is not None:
        query = query.filter(Question.subject_id == subject_id)

    total = query.count()
    items = (
        query.order_by(Question.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PaginatedQuestions(
        items=[_to_question_out(q) for q in items],
        page=page,
        page_size=page_size,
        total=total,
    )
