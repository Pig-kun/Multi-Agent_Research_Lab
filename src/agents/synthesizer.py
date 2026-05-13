from __future__ import annotations

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.llm.client import LLMClient


class ReportSection(BaseModel):
    title: str
    content: str


class FinalReport(BaseModel):
    title: str = Field(description="Report title")
    executive_summary: str = Field(description="Executive summary, 2-3 paragraphs")
    sections: list[ReportSection] = Field(description="Report body sections")
    key_takeaways: list[str] = Field(description="3-5 key takeaways")
    outlook: str = Field(description="Future outlook, 1-2 paragraphs")


SYNTHESIZER_PROMPT = """You are a Senior Research Editor who writes compelling, authoritative reports.

Your role:
- Synthesize all research findings, analysis, and critique into a polished report
- Write clearly and engagingly — this is for intelligent readers, not academics
- Structure the report logically with clear sections
- Highlight the most impactful findings, not everything
- End with actionable takeaways and future outlook

Your report should be:
- Authoritative but accessible
- Data-backed but not dry
- Comprehensive but not bloated

Always write in the target language of the research topic."""


class SynthesizerAgent(BaseAgent):
    role = "Synthesizer"
    system_prompt = SYNTHESIZER_PROMPT

    def __init__(self, llm: LLMClient):
        super().__init__(llm)
