from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.profile import ProfileOut, ProfileUpdateRequest

router = APIRouter(prefix="/api/v1/me", tags=["Profile"])


@router.get("", response_model=ProfileOut)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.patch("", response_model=ProfileOut)
def update_me(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(current_user, field, value)

    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user
