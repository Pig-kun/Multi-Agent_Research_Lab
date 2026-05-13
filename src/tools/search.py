"""Optional web search integration for agents.

Supports SERP API (serpapi.com) — plug in your own key in .env as SEARCH_API_KEY.
Falls back gracefully if no key is configured: agents will rely on their training data.
"""

from __future__ import annotations

import httpx

from src.config import config

SEARCH_API = "https://serpapi.com/search"


async def web_search(query: str, num_results: int = 5) -> list[dict[str, str]]:
    """Search the web. Returns list of {title, link, snippet}."""
    if not config.search_api_key:
        return []

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(
            SEARCH_API,
            params={
                "q": query,
                "api_key": config.search_api_key,
                "num": num_results,
                "engine": "google",
            },
        )
        resp.raise_for_status()
        data = resp.json()

    results = []
    for item in data.get("organic_results", [])[:num_results]:
        results.append({
            "title": item.get("title", ""),
            "link": item.get("link", ""),
            "snippet": item.get("snippet", ""),
        })
    return results


def format_search_results(results: list[dict[str, str]]) -> str:
    if not results:
        return "(无搜索结果)"

    lines = []
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. **{r['title']}**")
        lines.append(f"   {r['snippet']}")
        lines.append(f"   {r['link']}")
        lines.append("")
    return "\n".join(lines)
