from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.document import Document
from app.models.subject import Subject
from app.models.user import User

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    subjects_count = db.query(Subject).filter(Subject.user_id == current_user.id).count()
    study_materials = (
        db.query(Document)
        .filter(
            Document.user_id == current_user.id,
            Document.document_type == "notes",
            Document.status == "ready",
        )
        .count()
    )
    pyqs_analyzed = (
        db.query(Document)
        .filter(
            Document.user_id == current_user.id,
            Document.document_type == "pyq",
            Document.status == "ready",
        )
        .count()
    )

    recent_docs = (
        db.query(Document)
        .filter(Document.user_id == current_user.id)
        .order_by(Document.uploaded_at.desc())
        .limit(5)
        .all()
    )

    return {
        "counts": {
            "subjects": subjects_count,
            "study_materials": study_materials,
            "pyqs_analyzed": pyqs_analyzed,
            "important_topics": 0,
        },
        "recent_activity": [
            {
                "type": "upload",
                "subject_id": doc.subject_id,
                "label": f"Uploaded {doc.file_name}",
                "created_at": doc.uploaded_at,
            }
            for doc in recent_docs
        ],
    }
