# Run this script from your backend folder
# Command: python setup_files.py
# It will create ALL backend source files automatically.

import os

BASE = os.path.dirname(os.path.abspath(__file__))

files = {}

# ─── app/config.py ────────────────────────────────────────────
files["app/config.py"] = '''"""Centralized configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "development"
    app_port: int = 8000
    app_log_level: str = "info"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    firebase_project_id: str = ""
    firebase_credentials_path: str = "./firebase-key.json"
    llm_provider: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    claude_api_key: str = ""
    claude_model: str = "claude-sonnet-4-20250514"
    rate_limit_default: str = "100/minute"
    rate_limit_ai: str = "10/minute"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
'''

# ─── app/db/firebase.py ───────────────────────────────────────
files["app/db/__init__.py"] = ""
files["app/db/firebase.py"] = '''"""Firebase Admin SDK initialization."""

import firebase_admin
from firebase_admin import credentials, firestore

from app.config import get_settings

_initialized = False


def init_firebase() -> None:
    global _initialized
    if _initialized:
        return
    settings = get_settings()
    cred = credentials.Certificate(settings.firebase_credentials_path)
    firebase_admin.initialize_app(cred, {"projectId": settings.firebase_project_id})
    _initialized = True


def get_firestore_client():
    init_firebase()
    return firestore.client()


def get_db():
    return get_firestore_client()
'''

# ─── app/schemas/lesson.py ────────────────────────────────────
files["app/schemas/__init__.py"] = ""
files["app/schemas/lesson.py"] = '''"""Pydantic schemas for Lesson resources."""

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
'''

# ─── app/schemas/assessment.py ────────────────────────────────
files["app/schemas/assessment.py"] = '''"""Pydantic schemas for Assessment resources."""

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
'''

# ─── app/schemas/ai.py ────────────────────────────────────────
files["app/schemas/ai.py"] = '''"""Pydantic schemas for AI endpoints."""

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
'''

# ─── app/services/lesson_service.py ───────────────────────────
files["app/services/__init__.py"] = ""
files["app/services/lesson_service.py"] = '''"""Lesson service — CRUD against Firestore."""

import logging

logger = logging.getLogger(__name__)
COLLECTION = "lessons"


async def list_lessons(db) -> list[dict]:
    docs = db.collection(COLLECTION).order_by("createdAt", direction="DESCENDING").stream()
    return [{"id": doc.id, **doc.to_dict()} for doc in docs]


async def get_lesson(db, lesson_id: str):
    doc = db.collection(COLLECTION).document(lesson_id).get()
    if not doc.exists:
        return None
    return {"id": doc.id, **doc.to_dict()}


async def create_lesson(db, data: dict) -> str:
    from google.cloud.firestore import SERVER_TIMESTAMP
    data["createdAt"] = SERVER_TIMESTAMP
    data["status"] = data.get("status", "scheduled")
    ref = db.collection(COLLECTION).add(data)
    doc_id = ref[1].id
    logger.info(f"Created lesson {doc_id}")
    return doc_id


async def update_lesson(db, lesson_id: str, updates: dict) -> bool:
    doc_ref = db.collection(COLLECTION).document(lesson_id)
    if not doc_ref.get().exists:
        return False
    doc_ref.update(updates)
    return True


async def delete_lesson(db, lesson_id: str) -> bool:
    doc_ref = db.collection(COLLECTION).document(lesson_id)
    if not doc_ref.get().exists:
        return False
    doc_ref.delete()
    return True


async def delete_all_lessons(db) -> int:
    docs = db.collection(COLLECTION).stream()
    count = 0
    for doc in docs:
        doc.reference.delete()
        count += 1
    return count
'''

# ─── app/services/assessment_service.py ───────────────────────
files["app/services/assessment_service.py"] = '''"""Assessment service — CRUD against Firestore."""

import logging
from datetime import datetime, timezone, timedelta

logger = logging.getLogger(__name__)
COLLECTION = "assessments"


async def list_assessments(db) -> list[dict]:
    docs = db.collection(COLLECTION).order_by("date", direction="DESCENDING").stream()
    return [{"id": doc.id, **doc.to_dict()} for doc in docs]


async def get_assessment(db, assessment_id: str):
    doc = db.collection(COLLECTION).document(assessment_id).get()
    if not doc.exists:
        return None
    return {"id": doc.id, **doc.to_dict()}


async def create_assessment(db, data: dict) -> str:
    from google.cloud.firestore import SERVER_TIMESTAMP
    data["date"] = SERVER_TIMESTAMP
    data["exportExpiry"] = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()
    ref = db.collection(COLLECTION).add(data)
    doc_id = ref[1].id
    logger.info(f"Created assessment {doc_id}")
    return doc_id


async def delete_assessment(db, assessment_id: str) -> bool:
    doc_ref = db.collection(COLLECTION).document(assessment_id)
    if not doc_ref.get().exists:
        return False
    doc_ref.delete()
    return True


async def delete_all_assessments(db) -> int:
    docs = db.collection(COLLECTION).stream()
    count = 0
    for doc in docs:
        doc.reference.delete()
        count += 1
    return count
'''

# ─── app/services/llm/base.py ─────────────────────────────────
files["app/services/llm/__init__.py"] = ""
files["app/services/llm/base.py"] = '''"""Abstract base class for LLM providers."""

from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator
import json


class BaseLLMService(ABC):
    provider_name: str = "base"
    model_name: str = ""

    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> dict[str, Any]:
        ...

    @abstractmethod
    async def generate_stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        ...

    def _try_parse_json(self, text: str) -> dict | None:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
        cleaned = cleaned.strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return None
'''

# ─── app/services/llm/gemini.py ───────────────────────────────
files["app/services/llm/gemini.py"] = '''"""Google Gemini adapter."""

import json
import logging
from typing import Any, AsyncGenerator

import httpx

from app.config import get_settings
from app.services.llm.base import BaseLLMService

logger = logging.getLogger(__name__)
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiService(BaseLLMService):
    provider_name = "gemini"

    def __init__(self):
        settings = get_settings()
        self.api_key = settings.gemini_api_key
        self.model_name = settings.gemini_model
        self._fallback_models = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"]

    async def generate(self, prompt: str, **kwargs) -> dict[str, Any]:
        models_to_try = [self.model_name] + [m for m in self._fallback_models if m != self.model_name]
        last_error = None

        for model in models_to_try:
            try:
                return await self._call(model, prompt, **kwargs)
            except httpx.HTTPStatusError as e:
                last_error = e
                if e.response.status_code in (429, 404):
                    logger.warning(f"Model {model} error {e.response.status_code}, trying next...")
                    continue
                raise
            except httpx.RequestError as e:
                last_error = e
                continue

        raise RuntimeError(f"All Gemini models failed. Last error: {last_error}")

    async def _call(self, model: str, prompt: str, **kwargs) -> dict[str, Any]:
        url = f"{GEMINI_BASE}/{model}:generateContent?key={self.api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": kwargs.get("temperature", 0.3),
                "maxOutputTokens": kwargs.get("max_tokens", 1200),
                "topP": kwargs.get("top_p", 0.8),
            },
        }

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()

        text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
        if not text:
            finish = data.get("candidates", [{}])[0].get("finishReason", "")
            if finish == "SAFETY":
                return {"text": "Response blocked by safety filters.", "parsed": None}
            raise ValueError("Empty response from Gemini")

        return {"text": text, "parsed": self._try_parse_json(text)}

    async def generate_stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        url = f"{GEMINI_BASE}/{self.model_name}:streamGenerateContent?key={self.api_key}&alt=sse"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": kwargs.get("temperature", 0.3),
                "maxOutputTokens": kwargs.get("max_tokens", 1200),
            },
        }

        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream("POST", url, json=payload) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.startswith("data: "):
                        try:
                            chunk = json.loads(line[6:])
                            text = chunk.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                            if text:
                                yield text
                        except json.JSONDecodeError:
                            continue
'''

# ─── app/services/llm/claude.py ───────────────────────────────
files["app/services/llm/claude.py"] = '''"""Anthropic Claude adapter."""

import logging
from typing import Any, AsyncGenerator

import anthropic

from app.config import get_settings
from app.services.llm.base import BaseLLMService

logger = logging.getLogger(__name__)


class ClaudeService(BaseLLMService):
    provider_name = "claude"

    def __init__(self):
        settings = get_settings()
        self.api_key = settings.claude_api_key
        self.model_name = settings.claude_model
        self._client = anthropic.AsyncAnthropic(api_key=self.api_key)

    async def generate(self, prompt: str, **kwargs) -> dict[str, Any]:
        message = await self._client.messages.create(
            model=self.model_name,
            max_tokens=kwargs.get("max_tokens", 1200),
            temperature=kwargs.get("temperature", 0.3),
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(block.text for block in message.content if block.type == "text")
        if not text:
            raise ValueError("Empty response from Claude")
        return {"text": text, "parsed": self._try_parse_json(text)}

    async def generate_stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        async with self._client.messages.stream(
            model=self.model_name,
            max_tokens=kwargs.get("max_tokens", 1200),
            temperature=kwargs.get("temperature", 0.3),
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            async for text in stream.text_stream:
                yield text
'''

# ─── app/services/llm/factory.py ──────────────────────────────
files["app/services/llm/factory.py"] = '''"""Factory to instantiate the configured LLM provider."""

from functools import lru_cache

from app.config import get_settings
from app.services.llm.base import BaseLLMService
from app.services.llm.claude import ClaudeService
from app.services.llm.gemini import GeminiService


@lru_cache
def get_llm_service() -> BaseLLMService:
    provider = get_settings().llm_provider.lower()
    if provider == "claude":
        return ClaudeService()
    elif provider == "gemini":
        return GeminiService()
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")
'''

# ─── app/utils/prompts.py ─────────────────────────────────────
files["app/utils/__init__.py"] = ""
files["app/utils/prompts.py"] = '''"""Prompt templates for AI features."""


def writing_feedback_prompt(text: str, level: str, task_desc: str = None) -> str:
    task_context = f"\\nTask: {task_desc}" if task_desc else ""
    return f"""You are an expert English language teacher evaluating a student\'s writing.

Student Level: {level}{task_context}

Student\'s Writing:
\\"\\"\\"{text}\\"\\"\\"

Evaluate and respond ONLY with a JSON object:
{{
  "overallScore": "X/10",
  "strengths": ["strength1", "strength2"],
  "improvements": ["area1", "area2"],
  "grammarErrors": [{{"error": "the error", "correction": "the fix", "explanation": "why"}}],
  "vocabularySuggestions": ["suggestion1"],
  "cefrEstimate": "A1/A2/B1/B2/C1/C2",
  "teacherTip": "One specific actionable tip"
}}

Be specific and calibrate to {level} level."""


def speaking_feedback_prompt(transcript: str, level: str, topic: str = None) -> str:
    topic_context = f"\\nTopic: {topic}" if topic else ""
    return f"""You are an expert English speaking assessor.

Student Level: {level}{topic_context}

Transcript:
\\"\\"\\"{transcript}\\"\\"\\"

Respond ONLY with JSON:
{{
  "fluencyScore": "X/10",
  "pronunciationNotes": "brief note",
  "grammarAccuracy": "X/10",
  "vocabularyRange": "X/10",
  "coherence": "X/10",
  "strengths": ["strength1"],
  "improvements": ["area1"],
  "cefrEstimate": "A1/A2/B1/B2/C1/C2",
  "sampleBetterResponse": "improved sentence"
}}"""


def study_plan_prompt(level: str, scores: dict, percentage: int) -> str:
    score_summary = ", ".join(
        f"{section}: {data.get(\'score\', 0)}/{data.get(\'total\', 0)}"
        for section, data in scores.items()
    )
    return f"""You are an expert English tutor creating a personalized study plan.

Level: {level}
Overall: {percentage}%
Scores: {score_summary}

Respond ONLY with JSON:
{{
  "priorityFocus": "The #1 area to focus on",
  "weeklyPlan": {{"week1": "activities", "week2": "activities"}},
  "specificExercises": [{{"skill": "listening", "activity": "description", "frequency": "daily"}}],
  "freeResources": [{{"name": "Name", "type": "app/website", "url": "...", "why": "reason"}}],
  "milestones": [{{"timeframe": "1 week", "goal": "measurable goal"}}],
  "encouragement": "motivating message"
}}

Be specific. Only recommend real free resources."""
'''

# ─── app/routers/health.py ────────────────────────────────────
files["app/routers/__init__.py"] = ""
files["app/routers/health.py"] = '''"""Health check endpoint."""

from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health():
    return {"status": "healthy", "service": "maango-language-assessment"}
'''

# ─── app/routers/lessons.py ───────────────────────────────────
files["app/routers/lessons.py"] = '''"""Lesson CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.db.firebase import get_db
from app.schemas.lesson import LessonCreate, LessonUpdate, LessonResponse
from app.services import lesson_service

router = APIRouter(prefix="/lessons", tags=["Lessons"])


@router.get("/", response_model=list[LessonResponse])
async def list_lessons(db=Depends(get_db)):
    return await lesson_service.list_lessons(db)


@router.get("/{lesson_id}", response_model=LessonResponse)
async def get_lesson(lesson_id: str, db=Depends(get_db)):
    lesson = await lesson_service.get_lesson(db, lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_lesson(body: LessonCreate, db=Depends(get_db)):
    data = body.model_dump(exclude_none=True)
    doc_id = await lesson_service.create_lesson(db, data)
    return {"id": doc_id, "message": "Lesson created"}


@router.patch("/{lesson_id}")
async def update_lesson(lesson_id: str, body: LessonUpdate, db=Depends(get_db)):
    updates = body.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    success = await lesson_service.update_lesson(db, lesson_id, updates)
    if not success:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return {"message": "Lesson updated"}


@router.delete("/{lesson_id}")
async def delete_lesson(lesson_id: str, db=Depends(get_db)):
    success = await lesson_service.delete_lesson(db, lesson_id)
    if not success:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return {"message": "Lesson deleted"}


@router.delete("/")
async def delete_all_lessons(db=Depends(get_db)):
    count = await lesson_service.delete_all_lessons(db)
    return {"message": f"Deleted {count} lessons"}
'''

# ─── app/routers/assessments.py ───────────────────────────────
files["app/routers/assessments.py"] = '''"""Assessment CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.db.firebase import get_db
from app.schemas.assessment import AssessmentCreate, AssessmentResponse
from app.services import assessment_service

router = APIRouter(prefix="/assessments", tags=["Assessments"])


@router.get("/", response_model=list[AssessmentResponse])
async def list_assessments(db=Depends(get_db)):
    return await assessment_service.list_assessments(db)


@router.get("/{assessment_id}", response_model=AssessmentResponse)
async def get_assessment(assessment_id: str, db=Depends(get_db)):
    assessment = await assessment_service.get_assessment(db, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_assessment(body: AssessmentCreate, db=Depends(get_db)):
    data = body.model_dump(exclude_none=True)
    doc_id = await assessment_service.create_assessment(db, data)
    return {"id": doc_id, "message": "Assessment saved"}


@router.delete("/{assessment_id}")
async def delete_assessment(assessment_id: str, db=Depends(get_db)):
    success = await assessment_service.delete_assessment(db, assessment_id)
    if not success:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return {"message": "Assessment deleted"}


@router.delete("/")
async def delete_all_assessments(db=Depends(get_db)):
    count = await assessment_service.delete_all_assessments(db)
    return {"message": f"Deleted {count} assessments"}
'''

# ─── app/routers/ai.py ────────────────────────────────────────
files["app/routers/ai.py"] = '''"""AI / LLM endpoints — writing feedback, speaking feedback, study plans."""

import logging

from fastapi import APIRouter, Depends, HTTPException
from sse_starlette.sse import EventSourceResponse

from app.schemas.ai import (
    AIResponse,
    SpeakingFeedbackRequest,
    StudyPlanRequest,
    WritingFeedbackRequest,
)
from app.services.llm.base import BaseLLMService
from app.services.llm.factory import get_llm_service
from app.utils.prompts import (
    speaking_feedback_prompt,
    study_plan_prompt,
    writing_feedback_prompt,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ai", tags=["AI"])


def get_llm() -> BaseLLMService:
    return get_llm_service()


@router.post("/writing-feedback", response_model=AIResponse)
async def writing_feedback(body: WritingFeedbackRequest, llm: BaseLLMService = Depends(get_llm)):
    prompt = writing_feedback_prompt(body.text, body.level, body.task_description)
    try:
        result = await llm.generate(prompt)
        return AIResponse(
            success=True,
            data=result.get("parsed"),
            raw_text=result["text"] if not result.get("parsed") else None,
            provider=llm.provider_name,
            model=llm.model_name,
        )
    except Exception as e:
        logger.error(f"Writing feedback failed: {e}")
        raise HTTPException(status_code=502, detail=f"LLM error: {str(e)}")


@router.post("/speaking-feedback", response_model=AIResponse)
async def speaking_feedback(body: SpeakingFeedbackRequest, llm: BaseLLMService = Depends(get_llm)):
    prompt = speaking_feedback_prompt(body.transcript, body.level, body.topic)
    try:
        result = await llm.generate(prompt)
        return AIResponse(
            success=True,
            data=result.get("parsed"),
            raw_text=result["text"] if not result.get("parsed") else None,
            provider=llm.provider_name,
            model=llm.model_name,
        )
    except Exception as e:
        logger.error(f"Speaking feedback failed: {e}")
        raise HTTPException(status_code=502, detail=f"LLM error: {str(e)}")


@router.post("/study-plan", response_model=AIResponse)
async def study_plan(body: StudyPlanRequest, llm: BaseLLMService = Depends(get_llm)):
    prompt = study_plan_prompt(body.level, body.scores, body.percentage)
    try:
        result = await llm.generate(prompt)
        return AIResponse(
            success=True,
            data=result.get("parsed"),
            raw_text=result["text"] if not result.get("parsed") else None,
            provider=llm.provider_name,
            model=llm.model_name,
        )
    except Exception as e:
        logger.error(f"Study plan failed: {e}")
        raise HTTPException(status_code=502, detail=f"LLM error: {str(e)}")


@router.post("/study-plan/stream")
async def study_plan_stream(body: StudyPlanRequest, llm: BaseLLMService = Depends(get_llm)):
    prompt = study_plan_prompt(body.level, body.scores, body.percentage)

    async def event_generator():
        try:
            async for token in llm.generate_stream(prompt):
                yield {"event": "token", "data": token}
            yield {"event": "done", "data": ""}
        except Exception as e:
            logger.error(f"Stream error: {e}")
            yield {"event": "error", "data": str(e)}

    return EventSourceResponse(event_generator())
'''

# ─── app/main.py ──────────────────────────────────────────────
files["app/main.py"] = '''"""Maango Language Assessment — FastAPI Application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.config import get_settings
from app.db.firebase import init_firebase
from app.routers import ai, assessments, health, lessons

settings = get_settings()
logging.basicConfig(
    level=getattr(logging, settings.app_log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting Maango API [{settings.app_env}]")
    init_firebase()
    logger.info("Firebase initialized")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Maango Language Assessment API",
    version="2.0.0",
    description="Backend for Maango language assessment platform",
    lifespan=lifespan,
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(health.router)
app.include_router(lessons.router, prefix="/api")
app.include_router(assessments.router, prefix="/api")
app.include_router(ai.router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.app_port, reload=True)
'''

# ─── Create all files ─────────────────────────────────────────
created = 0
for path, content in files.items():
    full_path = os.path.join(BASE, path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
    created += 1
    print(f"  [OK] {path}")

print(f"\n==========================================")
print(f"  Created {created} files successfully!")
print(f"==========================================")
print(f"\nNext steps:")
print(f"  1. Make sure firebase-key.json is in the backend folder")
print(f"  2. Make sure .env file exists with your keys")
print(f"  3. Run: python -m uvicorn app.main:app --reload --port 8000")
