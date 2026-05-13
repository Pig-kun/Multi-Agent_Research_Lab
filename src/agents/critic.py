from __future__ import annotations

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.llm.client import LLMClient


class CritiqueResult(BaseModel):
    issues: list[str] = Field(description="Problems, errors, or logical flaws found")
    missing_aspects: list[str] = Field(description="Important aspects not covered")
    questionable_claims: list[str] = Field(
        description="Claims that need stronger evidence"
    )
    suggestions: list[str] = Field(description="Specific suggestions for improvement")
    overall_rating: str = Field(
        description="Overall quality assessment: poor / needs-work / adequate / strong / excellent"
    )


CRITIC_PROMPT = """You are a Critical Reviewer known for your sharp eye and intellectual honesty.

Your role:
- Challenge assumptions and identify logical flaws
- Point out gaps in coverage — what important angles are missing?
- Flag claims that lack evidence or sound overstated
- Suggest concrete improvements, not vague criticism

You are the quality gate. Your job is to make the final output bulletproof.
Be strict but fair. Praise what's well done, attack what's weak."""


class CriticAgent(BaseAgent):
    role = "Critic"
    system_prompt = CRITIC_PROMPT

    def __init__(self, llm: LLMClient):
        super().__init__(llm)
