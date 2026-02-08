"""Pydantic schemas for AI endpoints."""

from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator
import bleach


class WritingFeedbackRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10000)
    level: str
    task_description: Optional[str] = Field(None, max_length=1000)

    @field_validator("text", "task_description", mode="before")
    @classmethod
    def sanitize(cls, v):
        if v is None:
            return v
        return bleach.clean(v.strip(), tags=[], strip=True)


class SpeakingFeedbackRequest(BaseModel):
    transcript: str = Field(..., min_length=1, max_length=10000)
    level: str
    topic: Optional[str] = Field(None, max_length=500)

    @field_validator("transcript", "topic", mode="before")
    @classmethod
    def sanitize(cls, v):
        if v is None:
            return v
        return bleach.clean(v.strip(), tags=[], strip=True)


class StudyPlanRequest(BaseModel):
    level: str
    scores: dict[str, Any] = {}
    percentage: int = Field(0, ge=0, le=100)
    student_name: Optional[str] = Field(None, max_length=200)


class AIResponse(BaseModel):
    success: bool
    data: Optional[dict[str, Any]] = None
    raw_text: Optional[str] = None
    error: Optional[str] = None
    provider: str = ""
    model: str = ""
