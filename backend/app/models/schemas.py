import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field

from app.models.db_models import ScanStatus, UserRole


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = None
    role: UserRole = UserRole.VIEWER


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str | None
    role: UserRole
    is_verified: bool

    model_config = {"from_attributes": True}


class VulnerabilityResponse(BaseModel):
    id: uuid.UUID
    category: str
    title: str
    description: str
    severity: str
    file_path: str
    line_number: int
    code_snippet: str | None
    recommendation: str | None
    auto_fixable: bool
    fixed_code: str | None
    cwe_id: str | None

    model_config = {"from_attributes": True}


class ScanResponse(BaseModel):
    id: uuid.UUID
    project_name: str
    status: ScanStatus
    security_score: float | None
    score_after_fix: float | None
    category_scores: dict[str, Any] | None
    missing_controls: list[str] | None
    file_count: int
    created_at: datetime
    completed_at: datetime | None
    vulnerabilities: list[VulnerabilityResponse] = []

    model_config = {"from_attributes": True}


class ScanSummary(BaseModel):
    id: uuid.UUID
    project_name: str
    status: ScanStatus
    security_score: float | None
    score_after_fix: float | None
    file_count: int
    vulnerability_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class ScoreBreakdown(BaseModel):
    total_score: float
    score_after_fix: float | None
    categories: dict[str, dict[str, Any]]
    missing_controls: list[str]
    improvement_potential: float


class WebSocketMessage(BaseModel):
    type: str
    scan_id: str | None = None
    progress: int | None = None
    message: str | None = None
    vulnerability: dict[str, Any] | None = None
    score: float | None = None
