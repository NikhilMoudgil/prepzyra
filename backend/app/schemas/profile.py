from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class ProfileOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    college: str | None = None
    branch: str | None = None
    semester: int | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProfileUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    college: str | None = Field(default=None, max_length=200)
    branch: str | None = Field(default=None, max_length=200)
    semester: int | None = Field(default=None, ge=1, le=12)
