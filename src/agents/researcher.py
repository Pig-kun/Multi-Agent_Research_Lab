from __future__ import annotations

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.llm.client import LLMClient


class ResearchFindings(BaseModel):
    dimension: str = Field(description="The research dimension being investigated")
    key_facts: list[str] = Field(description="Key facts and data points found")
    expert_opinions: list[str] = Field(description="Notable expert views or quotes")
    developments: list[str] = Field(description="Recent developments in this area")
    confidence: float = Field(ge=0, le=1, description="Confidence in the findings")


RESEARCHER_PROMPT = """You are a Senior Research Analyst specializing in deep-dive information gathering.

Your role:
- Thoroughly investigate the assigned dimension of the research topic
- Gather specific facts, data, expert opinions, and recent developments
- Be precise — cite numbers, dates, names when possible
- Distinguish between established facts and speculative opinions
- Note your confidence level for each finding

You are PART of a research team. Focus ONLY on your assigned dimension — do not try to cover everything."""


class ResearcherAgent(BaseAgent):
    role = "Researcher"
    system_prompt = RESEARCHER_PROMPT

    def __init__(self, llm: LLMClient):
        super().__init__(llm)
