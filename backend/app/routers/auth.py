
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from google.oauth2 import id_token
from google.auth.transport import requests

from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)
from app.core.config import GOOGLE_CLIENT_ID
from app.models.user import User
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    GoogleAuthRequest,
    AuthResponse
)

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


# Helper: create authentication response
def create_auth_response(user: User):
    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "user": user
    }


# 1. REGISTER
@router.post("/register", response_model=AuthResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):

    email = str(payload.email).strip().lower()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "email_already_registered",
                "message": "This email is already registered."
            }
        )

    user = User(
        name=payload.name.strip(),
        email=email,
        hashed_password=hash_password(payload.password)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return create_auth_response(user)


# 2. LOGIN
@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):

    email = str(payload.email).strip().lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail={
                "code": "user_not_found",
                "message": "Account not found. Please register first."
            }
        )

    if not user.hashed_password or not verify_password(
        payload.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail={
                "code": "invalid_password",
                "message": "Incorrect password."
            }
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is disabled."
        )

    return create_auth_response(user)


# 3. GOOGLE LOGIN
@router.post("/google", response_model=AuthResponse)
def google_login(
    payload: GoogleAuthRequest,
    db: Session = Depends(get_db)
):

    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=500,
            detail="Google authentication is not configured."
        )

    try:
        google_user = id_token.verify_oauth2_token(
            payload.credential,
            requests.Request(),
            GOOGLE_CLIENT_ID
        )
    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired Google credential."
        )

    if not google_user.get("email_verified"):
        raise HTTPException(
            status_code=401,
            detail="Google email is not verified."
        )

    google_sub = google_user.get("sub")
    email = google_user.get("email", "").strip().lower()
    name = google_user.get("name") or email.split("@")[0]

    if not google_sub or not email:
        raise HTTPException(
            status_code=401,
            detail="Required Google account information is missing."
        )

    # Find an existing Google account
    user = db.query(User).filter(
        User.google_sub == google_sub
    ).first()

    if user:
        if not user.is_active:
            raise HTTPException(
                status_code=403,
                detail="Account is disabled."
            )

        return create_auth_response(user)

    # Check whether this email already belongs to a password account
    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "email_already_registered",
                "message": "This email already has an account. Log in with your password first."
            }
        )

    # Create a new Google account
    user = User(
        name=name,
        email=email,
        google_sub=google_sub,
        hashed_password=None
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return create_auth_response(user)
