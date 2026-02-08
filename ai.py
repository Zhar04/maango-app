"""AI / LLM endpoints — writing feedback, speaking feedback, study plans.

Supports both synchronous JSON responses and SSE streaming.
"""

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


# ── Dependency ─────────────────────────────────────────────────
def get_llm() -> BaseLLMService:
    return get_llm_service()


# ── Writing Feedback ───────────────────────────────────────────
@router.post("/writing-feedback", response_model=AIResponse)
async def writing_feedback(
    body: WritingFeedbackRequest,
    llm: BaseLLMService = Depends(get_llm),
):
    """Evaluate student writing and return structured feedback."""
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


# ── Speaking Feedback ──────────────────────────────────────────
@router.post("/speaking-feedback", response_model=AIResponse)
async def speaking_feedback(
    body: SpeakingFeedbackRequest,
    llm: BaseLLMService = Depends(get_llm),
):
    """Evaluate student speaking transcript and return feedback."""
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


# ── Study Plan ─────────────────────────────────────────────────
@router.post("/study-plan", response_model=AIResponse)
async def study_plan(
    body: StudyPlanRequest,
    llm: BaseLLMService = Depends(get_llm),
):
    """Generate a personalized study plan based on assessment results."""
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
        logger.error(f"Study plan generation failed: {e}")
        raise HTTPException(status_code=502, detail=f"LLM error: {str(e)}")


# ── Streaming Study Plan (SSE) ────────────────────────────────
@router.post("/study-plan/stream")
async def study_plan_stream(
    body: StudyPlanRequest,
    llm: BaseLLMService = Depends(get_llm),
):
    """Stream a study plan response via Server-Sent Events."""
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
