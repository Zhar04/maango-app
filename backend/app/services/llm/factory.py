"""Factory to instantiate the configured LLM provider."""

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
