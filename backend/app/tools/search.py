"""Web search tool using DuckDuckGo with Tavily fallback."""

import time
from typing import Any, Dict, List

from app.config import get_settings
from app.logging_config import get_logger

logger = get_logger("agent")

SEARCH_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": (
            "Search the web for current information. Returns titles, URLs, and snippets."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query",
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results (default 5)",
                },
            },
            "required": ["query"],
        },
    },
}


def _search_duckduckgo(query: str, max_results: int) -> List[Dict[str, str]]:
    from duckduckgo_search import DDGS

    results = []
    with DDGS() as ddgs:
        for item in ddgs.text(query, max_results=max_results):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("href", item.get("link", "")),
                "snippet": item.get("body", item.get("snippet", "")),
            })
    return results


def _search_tavily(query: str, max_results: int) -> List[Dict[str, str]]:
    settings = get_settings()
    if not settings.tavily_api_key:
        return []

    from tavily import TavilyClient

    client = TavilyClient(api_key=settings.tavily_api_key)
    response = client.search(query=query, max_results=max_results)
    return [
        {
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("content", ""),
        }
        for r in response.get("results", [])
    ]


def execute_search(params: Dict[str, Any]) -> str:
    """Execute web search and return formatted results."""
    start = time.perf_counter()
    query = params.get("query", "").strip()
    max_results = min(int(params.get("max_results", 5)), 10)

    if not query:
        return "Error: Search query is required"

    results: List[Dict[str, str]] = []
    source = "none"

    try:
        results = _search_duckduckgo(query, max_results)
        source = "duckduckgo"
    except Exception as exc:
        logger.warning("DuckDuckGo search failed: %s", exc)

    if not results:
        try:
            results = _search_tavily(query, max_results)
            source = "tavily"
        except Exception as exc:
            logger.warning("Tavily search failed: %s", exc)

    duration = (time.perf_counter() - start) * 1000
    logger.info("Search: query='%s' results=%d source=%s (%.1fms)", query, len(results), source, duration)

    if not results:
        return f"No search results found for: {query}"

    formatted = []
    for i, r in enumerate(results, 1):
        formatted.append(
            f"{i}. **{r['title']}**\n   URL: {r['url']}\n   {r['snippet']}"
        )
    return "\n\n".join(formatted)
