from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel

from src.llm.client import LLMClient, TokenUsage


class AgentResult(BaseModel):
    agent_role: str
    content: str
    usage: TokenUsage = TokenUsage()


class BaseAgent(ABC):
    """Base agent with role definition and LLM integration."""

    role: str
    system_prompt: str

    def __init__(self, llm: LLMClient):
        self.llm = llm

    async def think(self, user_message: str, **kwargs: Any) -> str:
        """Send a message to this agent and get a text response."""
        return await self.llm.chat(
            messages=[{"role": "user", "content": user_message}],
            system=self.system_prompt,
            **kwargs,
        )

    async def run(self, task: str, **kwargs: Any) -> AgentResult:
        """Execute the agent's task and return structured result."""
        before = self.llm.total_usage.model_copy(deep=True)
        content = await self.think(task, **kwargs)
        usage = self.llm.total_usage.model_copy(deep=True)
        usage.input_tokens -= before.input_tokens
        usage.output_tokens -= before.output_tokens
        usage.cache_read_tokens -= before.cache_read_tokens
        return AgentResult(agent_role=self.role, content=content, usage=usage)

    async def run_structured(self, output_model: type[BaseModel], task: str, **kwargs: Any) -> BaseModel:
        """Execute and return structured pydantic output."""
        return await self.llm.chat_structured(
            output_model=output_model,
            messages=[{"role": "user", "content": task}],
            system=self.system_prompt,
            **kwargs,
        )
