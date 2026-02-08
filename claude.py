"""Anthropic Claude adapter — implements BaseLLMService."""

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
        try:
            message = await self._client.messages.create(
                model=self.model_name,
                max_tokens=kwargs.get("max_tokens", 1200),
                temperature=kwargs.get("temperature", 0.3),
                messages=[{"role": "user", "content": prompt}],
            )

            text = "".join(
                block.text for block in message.content if block.type == "text"
            )

            if not text:
                raise ValueError("Empty response from Claude")

            return {"text": text, "parsed": self._try_parse_json(text)}

        except anthropic.RateLimitError:
            logger.warning("Claude rate limited")
            raise
        except anthropic.APIError as e:
            logger.error(f"Claude API error: {e}")
            raise

    async def generate_stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        async with self._client.messages.stream(
            model=self.model_name,
            max_tokens=kwargs.get("max_tokens", 1200),
            temperature=kwargs.get("temperature", 0.3),
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            async for text in stream.text_stream:
                yield text
