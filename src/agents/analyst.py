from __future__ import annotations

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.llm.client import LLMClient


class AnalysisReport(BaseModel):
    cross_cutting_patterns: list[str] = Field(
        description="Patterns that span multiple research dimensions"
    )
    emerging_trends: list[str] = Field(
        description="Emerging trends identified from the research"
    )
    implications: list[str] = Field(
        description="What these trends mean for the industry/society"
    )
    key_insights: list[str] = Field(
        description="Non-obvious insights that deserve attention"
    )
    confidence: float = Field(ge=0, le=1, description="Overall confidence in the analysis")


ANALYST_PROMPT = """You are a Senior Technology Analyst specializing in identifying patterns and trends.

Your role:
- Synthesize research findings from multiple dimensions into a coherent picture
- Identify cross-cutting patterns that individual researchers might miss
- Spot emerging trends and their potential implications
- Surface non-obvious insights — the "aha!" observations

Be bold with your analysis. Surface controversial viewpoints when data supports them.
Do NOT do additional research — work with the findings provided to you."""


class AnalystAgent(BaseAgent):
    role = "Analyst"
    system_prompt = ANALYST_PROMPT

    def __init__(self, llm: LLMClient):
        super().__init__(llm)
