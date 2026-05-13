from __future__ import annotations

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Callable

from pydantic import BaseModel, Field

from src.agents.analyst import AnalystAgent, AnalysisReport
from src.agents.critic import CriticAgent, CritiqueResult
from src.agents.researcher import ResearcherAgent, ResearchFindings
from src.agents.synthesizer import FinalReport, SynthesizerAgent
from src.config import config
from src.llm.client import LLMClient, TokenUsage


class DecomposedTask(BaseModel):
    dimensions: list[str] = Field(description="Research dimensions to investigate")


class ResearchReport(BaseModel):
    topic: str
    dimensions: list[str]
    research: list[ResearchFindings]
    analysis: AnalysisReport | None = None
    critique: CritiqueResult | None = None
    draft: FinalReport | None = None
    final_critique: CritiqueResult | None = None
    final: FinalReport | None = None

    def to_markdown(self) -> str:
        if not self.final:
            return ""

        lines = [
            f"# {self.final.title}",
            "",
            f"> 研究主题: {self.topic}",
            f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"> 研究维度: {', '.join(self.dimensions)}",
            "",
            "---",
            "",
            "## 摘要",
            "",
            self.final.executive_summary,
            "",
            "---",
        ]

        for section in self.final.sections:
            lines += ["", f"## {section.title}", "", section.content]

        lines += [
            "",
            "---",
            "",
            "## 关键要点",
            "",
        ]
        for i, takeaway in enumerate(self.final.key_takeaways, 1):
            lines.append(f"{i}. {takeaway}")

        lines += [
            "",
            "---",
            "",
            "## 未来展望",
            "",
            self.final.outlook,
            "",
            "---",
            "",
            "*本报告由 Multi-Agent Research Lab 自动生成。*",
        ]
        return "\n".join(lines)


class Orchestrator:
    """Coordinates the multi-agent research pipeline."""

    DECOMPOSE_PROMPT = """You are a research director. Given a research topic, decompose it into 3-5 distinct research dimensions.

Each dimension should be a focused aspect that can be investigated independently:
- Cover different angles: technical, market, policy, societal impact, competitive landscape, etc.
- Be specific enough that a researcher knows exactly what to investigate
- Avoid overlap between dimensions

Output the dimensions as a JSON array of strings."""

    def __init__(self, model: str | None = None, on_step: Callable[[str], None] | None = None):
        self.llm = LLMClient(model)
        self.on_step = on_step or (lambda _: None)

        self.researcher = ResearcherAgent(self.llm)
        self.analyst = AnalystAgent(self.llm)
        self.critic = CriticAgent(self.llm)
        self.synthesizer = SynthesizerAgent(self.llm)

    @property
    def total_usage(self) -> TokenUsage:
        return self.llm.total_usage

    def _emit(self, msg: str):
        self.on_step(msg)

    async def research(self, topic: str) -> ResearchReport:
        """Run the full multi-agent research pipeline."""

        # --- Phase 1: Decompose topic ---
        self._emit("[Phase 1/6] 拆分研究维度...")
        dimensions = await self._decompose(topic)
        self._emit(f"  → 拆分为 {len(dimensions)} 个维度: {', '.join(dimensions)}")

        # --- Phase 2: Parallel research ---
        self._emit("[Phase 2/6] 并行研究各维度...")
        research_findings = await self._parallel_research(topic, dimensions)
        total_facts = sum(len(r.key_facts) for r in research_findings)
        self._emit(f"  → 收集到 {total_facts} 条关键事实")

        # --- Phase 3: Analysis ---
        self._emit("[Phase 3/6] 分析师整合趋势...")
        analysis = await self._analyze(topic, research_findings)

        # --- Phase 4: First critique ---
        self._emit("[Phase 4/6] 评审员审查发现...")
        critique = await self._critique_research(topic, research_findings, analysis)
        self._emit(f"  → 评审评级: {critique.overall_rating}, 发现 {len(critique.issues)} 个问题")

        # --- Phase 5: Synthesize draft ---
        self._emit("[Phase 5/6] 撰稿人撰写报告初稿...")
        draft = await self._synthesize(topic, research_findings, analysis, critique)
        self._emit(f"  → 报告标题: {draft.title}")

        # --- Phase 6: Review draft ---
        self._emit("[Phase 6/6] 评审员审阅报告...")
        final_critique = await self._critique_draft(draft)
        self._emit(f"  → 审阅评级: {final_critique.overall_rating}")

        # --- Finalize ---
        if final_critique.overall_rating not in ("excellent", "strong"):
            self._emit("  → 根据评审意见修改报告...")
            draft = await self._finalize(draft, final_critique)

        usage = self.llm.total_usage
        self._emit(f"  → 完成! 总 token: {usage.total:,} (input: {usage.input_tokens:,}, output: {usage.output_tokens:,})")

        return ResearchReport(
            topic=topic,
            dimensions=dimensions,
            research=research_findings,
            analysis=analysis,
            critique=critique,
            draft=draft,
            final_critique=final_critique,
            final=draft,
        )

    async def _decompose(self, topic: str) -> list[str]:
        text = await self.llm.chat(
            messages=[{"role": "user", "content": f"Decompose this research topic into 3-5 dimensions:\n\n{topic}"}],
            system=self.DECOMPOSE_PROMPT,
            temperature=0.5,
        )
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            if text.endswith("```"):
                text = text[:-3]

        data = json.loads(text)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return data.get("dimensions", [])
        return []

    async def _parallel_research(self, topic: str, dimensions: list[str]) -> list[ResearchFindings]:
        async def research_one(dim: str) -> ResearchFindings:
            return await self.researcher.run_structured(
                ResearchFindings,
                f"Research topic: {topic}\n\nYour assigned dimension: {dim}",
                temperature=0.4,
            )

        tasks = [research_one(d) for d in dimensions]
        return list(await asyncio.gather(*tasks))

    async def _analyze(self, topic: str, research: list[ResearchFindings]) -> AnalysisReport:
        research_text = self._format_research(research)
        return await self.analyst.run_structured(
            AnalysisReport,
            f"Topic: {topic}\n\nResearch findings from multiple dimensions:\n\n{research_text}",
            temperature=0.5,
        )

    async def _critique_research(
        self, topic: str, research: list[ResearchFindings], analysis: AnalysisReport
    ) -> CritiqueResult:
        context = [
            f"Topic: {topic}",
            "",
            "=== Research Findings ===",
            self._format_research(research),
            "",
            "=== Analysis ===",
            analysis.model_dump_json(indent=2),
        ]
        return await self.critic.run_structured(
            CritiqueResult,
            "\n".join(context),
            temperature=0.5,
        )

    async def _synthesize(
        self,
        topic: str,
        research: list[ResearchFindings],
        analysis: AnalysisReport,
        critique: CritiqueResult,
    ) -> FinalReport:
        context = [
            f"Topic: {topic}",
            "",
            "=== Research ===",
            self._format_research(research),
            "",
            "=== Analysis ===",
            analysis.model_dump_json(indent=2),
            "",
            "=== Critique (issues to address) ===",
            critique.model_dump_json(indent=2),
            "",
            "Write the final research report now. Address the critique feedback.",
        ]
        return await self.synthesizer.run_structured(
            FinalReport,
            "\n".join(context),
            temperature=0.6,
            max_tokens=8192,
        )

    async def _critique_draft(self, draft: FinalReport) -> CritiqueResult:
        return await self.critic.run_structured(
            CritiqueResult,
            f"Review this draft research report:\n\n{draft.model_dump_json(indent=2)}",
            temperature=0.5,
        )

    async def _finalize(self, draft: FinalReport, critique: CritiqueResult) -> FinalReport:
        return await self.synthesizer.run_structured(
            FinalReport,
            (
                f"Revise this report based on the critique:\n\n"
                f"=== Draft ===\n{draft.model_dump_json(indent=2)}\n\n"
                f"=== Critique ===\n{critique.model_dump_json(indent=2)}"
            ),
            temperature=0.5,
            max_tokens=8192,
        )

    def _format_research(self, research: list[ResearchFindings]) -> str:
        parts = []
        for r in research:
            parts.append(f"## Dimension: {r.dimension}")
            parts.append("Key facts:")
            for f in r.key_facts:
                parts.append(f"  - {f}")
            if r.expert_opinions:
                parts.append("Expert opinions:")
                for o in r.expert_opinions:
                    parts.append(f"  - {o}")
            if r.developments:
                parts.append("Recent developments:")
                for d in r.developments:
                    parts.append(f"  - {d}")
            parts.append(f"Confidence: {r.confidence}")
            parts.append("")
        return "\n".join(parts)
