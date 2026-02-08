"""Abstract base class for LLM providers."""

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
            cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
        cleaned = cleaned.strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return None
