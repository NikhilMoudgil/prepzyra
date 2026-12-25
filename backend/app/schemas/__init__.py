from app.schemas.auth import (
    AuthResponse,
    GoogleAuthRequest,
    LoginRequest,
    RegisterRequest,
    UserResponse,
)
from app.schemas.document import DocumentOut, DocumentUploadOut, PaginatedDocuments
from app.schemas.profile import ProfileOut, ProfileUpdateRequest
from app.schemas.question import (
    CitationOut,
    PaginatedQuestions,
    QuestionCreateRequest,
    QuestionOut,
)
from app.schemas.subject import (
    PaginatedSubjects,
    SubjectCreateRequest,
    SubjectOut,
    SubjectUpdateRequest,
)

__all__ = [
    "RegisterRequest",
    "LoginRequest",
    "GoogleAuthRequest",
    "UserResponse",
    "AuthResponse",
    "ProfileOut",
    "ProfileUpdateRequest",
    "SubjectCreateRequest",
    "SubjectUpdateRequest",
    "SubjectOut",
    "PaginatedSubjects",
    "DocumentUploadOut",
    "DocumentOut",
    "PaginatedDocuments",
    "QuestionCreateRequest",
    "CitationOut",
    "QuestionOut",
    "PaginatedQuestions",
]
