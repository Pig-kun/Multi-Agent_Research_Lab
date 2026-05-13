"""Multi-Agent Research Lab — CLI entry point."""

from __future__ import annotations

import argparse
import asyncio
import sys
from datetime import datetime

from src.config import config
from src.orchestrator import Orchestrator

DEMO_TOPIC = "量子计算在药物研发中的应用前景与挑战"


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Agent Research Lab — AI-powered collaborative research"
    )
    parser.add_argument("--topic", "-t", type=str, help="Research topic")
    parser.add_argument("--demo", "-d", action="store_true", help="Run with demo topic")
    parser.add_argument("--model", "-m", type=str, help="Model to use")
    parser.add_argument("--output", "-o", type=str, help="Output markdown file path")
    args = parser.parse_args()

    if not args.topic and not args.demo:
        parser.print_help()
        print("\nExample: python -m src.main --topic '量子计算在金融领域的应用前景'")
        sys.exit(1)

    topic = args.topic if args.topic else DEMO_TOPIC

    def on_step(msg: str):
        print(f"  {msg}")

    orchestrator = Orchestrator(model=args.model, on_step=on_step)

    print(f"\n{'='*60}")
    print(f"  Multi-Agent Research Lab")
    print(f"  模型: {orchestrator.llm.model}")
    print(f"  主题: {topic}")
    print(f"  时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    report = asyncio.run(orchestrator.research(topic))

    usage = orchestrator.total_usage
    cost = estimate_cost(usage)
    print(f"\n{'='*60}")
    print(f"  研究完成!")
    print(f"  Token 用量: {usage.total:,} (input: {usage.input_tokens:,}, output: {usage.output_tokens:,})")
    print(f"  估算费用: ${cost:.4f}")
    print(f"{'='*60}\n")

    markdown = report.to_markdown()
    print(markdown)

    output_path = args.output or (
        config.output_dir
        / f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    )
    output_path = str(output_path)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(markdown)
    print(f"\n报告已保存至: {output_path}")


def estimate_cost(usage) -> float:
    """Estimate cost based on typical API pricing ($2/M input, $8/M output)."""
    input_cost = (usage.input_tokens / 1_000_000) * 2.0
    output_cost = (usage.output_tokens / 1_000_000) * 8.0
    return input_cost + output_cost


if __name__ == "__main__":
    main()
