from datetime import datetime

from pydantic import BaseModel, EmailStr

from app.models.user import Role


# ── Auth ─────────────────────────────────────────────────────────────
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: str
    role: Role


# ── User ─────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: Role = Role.EMPLOYEE


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: Role
    is_active: int

    model_config = {"from_attributes": True}


# ── Document ─────────────────────────────────────────────────────────
class DocumentOut(BaseModel):
    id: int
    title: str
    filename: str
    category: str | None
    uploaded_by: int
    created_at: datetime

    model_config = {"from_attributes": True}


class SearchQuery(BaseModel):
    query: str
    top_k: int = 5


class SearchResult(BaseModel):
    document_id: int
    title: str
    category: str | None
    score: float
    snippet: str
    escalated: bool = False


class SearchResponse(BaseModel):
    results: list[SearchResult]
    escalated: bool
    message: str | None = None
