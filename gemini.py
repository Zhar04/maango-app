"""Google Gemini adapter — implements BaseLLMService."""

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
        models_to_try = [self.model_name] + [
            m for m in self._fallback_models if m != self.model_name
        ]

        last_error = None
        for model in models_to_try:
            try:
                return await self._call(model, prompt, **kwargs)
            except httpx.HTTPStatusError as e:
                last_error = e
                if e.response.status_code == 429:
                    logger.warning(f"Rate limited on {model}, trying next…")
                    continue
                if e.response.status_code == 404:
                    logger.warning(f"Model {model} not found, trying next…")
                    continue
                raise
            except httpx.RequestError as e:
                last_error = e
                logger.error(f"Network error calling {model}: {e}")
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
        url = (
            f"{GEMINI_BASE}/{self.model_name}:streamGenerateContent"
            f"?key={self.api_key}&alt=sse"
        )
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
                        import json
                        try:
                            chunk = json.loads(line[6:])
                            text = (
                                chunk.get("candidates", [{}])[0]
                                .get("content", {})
                                .get("parts", [{}])[0]
                                .get("text", "")
                            )
                            if text:
                                yield text
                        except json.JSONDecodeError:
                            continue
