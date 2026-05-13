import asyncio
import json
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel

from src.config import config

T = TypeVar("T", bound=BaseModel)


class TokenUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0

    @property
    def total(self) -> int:
        return self.input_tokens + self.output_tokens + self.cache_read_tokens

    def __add__(self, other: "TokenUsage") -> "TokenUsage":
        return TokenUsage(
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
            cache_read_tokens=self.cache_read_tokens + other.cache_read_tokens,
        )


class LLMClient:
    """Async OpenAI-compatible API client with retry and cost tracking."""

    def __init__(self, model: str | None = None):
        self.model = model or config.default_model
        self.base_url = config.api_base_url.rstrip("/")
        self._usage = TokenUsage()

    @property
    def total_usage(self) -> TokenUsage:
        return self._usage

    def _track_usage(self, input_tokens: int, output_tokens: int, cache_read: int = 0):
        self._usage = self._usage + TokenUsage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cache_read_tokens=cache_read,
        )

    async def chat(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
        system: str | None = None,
    ) -> str:
        """Send a chat completion request and return the text response."""
        full_messages = [{"role": "system", "content": system}] if system else []
        full_messages += messages

        for attempt in range(config.max_retries):
            try:
                async with httpx.AsyncClient(timeout=config.request_timeout) as client:
                    resp = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=config.headers,
                        json={
                            "model": self.model,
                            "messages": full_messages,
                            "temperature": temperature,
                            "max_tokens": max_tokens,
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()

                    usage = data.get("usage", {})
                    self._track_usage(
                        input_tokens=usage.get("prompt_tokens", 0),
                        output_tokens=usage.get("completion_tokens", 0),
                        cache_read=usage.get("prompt_tokens_details", {}).get(
                            "cached_tokens", 0
                        ),
                    )

                    choice = data["choices"][0]
                    content = choice["message"]["content"]
                    if content is None:
                        raise RuntimeError("LLM returned empty response")
                    return content

            except (httpx.TimeoutException, httpx.HTTPStatusError) as e:
                if attempt == config.max_retries - 1:
                    raise
                await asyncio.sleep(2**attempt)

        raise RuntimeError("Unreachable")

    async def chat_structured(
        self,
        output_model: type[T],
        messages: list[dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int = 4096,
        system: str | None = None,
    ) -> T:
        """Send a chat request and parse the response into a pydantic model."""
        json_schema = output_model.model_json_schema()
        schema_str = json.dumps(json_schema, ensure_ascii=False)

        full_system = (system or "") + (
            f"\n\nYou MUST respond in valid JSON that matches this schema:\n{schema_str}\n"
            "Only output the JSON. No markdown fences, no extra text."
        )

        text = await self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            system=full_system,
        )

        # Strip markdown fence if present
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            if text.endswith("```"):
                text = text[:-3]

        return output_model.model_validate_json(text)

    def reset_usage(self):
        self._usage = TokenUsage()
