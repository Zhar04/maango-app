"""Pydantic schemas for Lesson resources."""

from typing import Optional
from pydantic import BaseModel, Field, field_validator
import bleach


class LessonCreate(BaseModel):
    student_name: str = Field(..., min_length=1, max_length=200)
    phone: Optional[str] = Field(None, max_length=30)
    date_time: Optional[str] = None
    level: Optional[str] = None
    notes: Optional[str] = Field(None, max_length=2000)

    @field_validator("student_name", "notes", mode="before")
    @classmethod
    def sanitize_text(cls, v):
        if v is None:
            return v
        return bleach.clean(v.strip(), tags=[], strip=True)


class LessonUpdate(BaseModel):
    student_name: Optional[str] = Field(None, min_length=1, max_length=200)
    phone: Optional[str] = Field(None, max_length=30)
    date_time: Optional[str] = None
    level: Optional[str] = None
    notes: Optional[str] = Field(None, max_length=2000)
    status: Optional[str] = None
    assessment_id: Optional[str] = None

    @field_validator("student_name", "notes", mode="before")
    @classmethod
    def sanitize_text(cls, v):
        if v is None:
            return v
        return bleach.clean(v.strip(), tags=[], strip=True)


class LessonResponse(BaseModel):
    id: str
    student_name: str = ""
    phone: Optional[str] = None
    date_time: Optional[str] = None
    level: Optional[str] = None
    notes: Optional[str] = None
    status: str = "scheduled"
    assessment_id: Optional[str] = None
    created_at: Optional[str] = None
