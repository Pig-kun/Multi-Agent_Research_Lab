# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Multi-Agent Research Lab — an async multi-agent system that conducts deep research through agent collaboration. Agents assume specialized roles (Researcher, Analyst, Critic, Synthesizer) and coordinate through an orchestrator to produce comprehensive research reports.

## Tech Stack

- Python 3.11+ with asyncio
- OpenAI-compatible API (any provider: OpenAI, DeepSeek, Kimi, etc.)
- httpx for async HTTP
- pydantic for data models

## Project Structure

```
src/
├── main.py           # CLI entry point
├── config.py         # Env-based configuration
├── orchestrator.py   # Coordinates agent collaboration
├── llm/
│   └── client.py     # Async OpenAI-compatible API client
├── agents/
│   ├── base.py       # Base agent with common behavior
│   ├── researcher.py # Information gathering & summarization
│   ├── analyst.py    # Pattern identification & trend analysis
│   ├── critic.py     # Critical review & gap analysis
│   └── synthesizer.py # Report writing & finalization
└── tools/
    └── search.py     # Web search capability
outputs/              # Generated research reports
```

## Architecture

The system follows a **round-based collaboration** pattern, not a free-form chat:

1. **Decompose** — Orchestrator breaks the topic into N research dimensions
2. **Research** — Parallel Researcher agents gather information on each dimension
3. **Analyze** — Analyst identifies patterns, trends, and implications from research
4. **Critique** — Critic challenges assumptions, finds gaps, requests clarification
5. **Synthesize** — Synthesizer produces the draft report
6. **Review** — Critic reviews the draft, suggests improvements
7. **Finalize** — Synthesizer incorporates feedback, produces final report

Each round's output is structured (JSON via pydantic), not free text, so orchestrators can reliably parse and route information between agents.

## Key Design Decisions

- **Structured intermediate outputs**: Agents output pydantic models, not raw strings. This lets the orchestrator reliably extract and route findings between agents.
- **Parallel research**: Multiple Researcher instances run concurrently via `asyncio.gather`.
- **Cost tracking**: Every LLM call logs token usage. The orchestrator tracks total cost.
- **API-agnostic**: The LLM client works with any OpenAI-compatible endpoint. Switch providers by changing `API_BASE_URL` and `API_KEY`.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run a research task
python -m src.main --topic "量子计算在金融领域的应用前景"

# Run with specific model
python -m src.main --topic "..." --model deepseek-chat

# Run quick demo
python -m src.main --demo
```

## Code Conventions

- `async/await` throughout — all agent calls and API requests are async
- pydantic models for all structured data (agent outputs, config, messages)
- Type hints on all function signatures
- Configuration via environment variables or `.env` file, never hardcoded
