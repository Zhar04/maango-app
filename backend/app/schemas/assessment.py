"""Pydantic schemas for Assessment resources."""

from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator
import bleach


class SectionScore(BaseModel):
    score: int = 0
    total: int = 0
    percentage: int = 0


class AssessmentCreate(BaseModel):
    lesson_id: Optional[str] = None
    student_name: str = Field(..., min_length=1, max_length=200)
    level: str
    variant: int = Field(..., ge=1, le=4)
    scores: dict[str, Any] = {}
    total_score: int = 0
    max_score: int = 0
    percentage: int = Field(0, ge=0, le=100)
    recommendations: list[str] = []
    session_duration: Optional[str] = None
    notes: Optional[str] = Field(None, max_length=5000)
    answers_data: Optional[str] = None

    @field_validator("student_name", "notes", mode="before")
    @classmethod
    def sanitize_text(cls, v):
        if v is None:
            return v
        return bleach.clean(v.strip(), tags=[], strip=True)


class AssessmentResponse(BaseModel):
    id: str
    lesson_id: Optional[str] = None
    student_name: str = ""
    level: str = ""
    variant: int = 1
    scores: dict[str, Any] = {}
    total_score: int = 0
    max_score: int = 0
    percentage: int = 0
    recommendations: list[str] = []
    session_duration: Optional[str] = None
    notes: Optional[str] = None
    date: Optional[str] = None
    export_expiry: Optional[str] = None
