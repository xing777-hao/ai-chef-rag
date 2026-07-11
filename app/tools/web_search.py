from __future__ import annotations

import hashlib
import json
from typing import Any

from langchain_core.tools import tool
from langchain_tavily import TavilySearch

from app.common.logger import logger


_tavily = TavilySearch(
    max_results=5,
    topic="general",
    include_images=False,
)


def _normalize_results(raw: Any) -> list[dict[str, Any]]:
    if isinstance(raw, dict):
        candidates = raw.get("results", [])
    elif isinstance(raw, list):
        candidates = raw
    else:
        candidates = []

    normalized = []
    for candidate in candidates:
        if not isinstance(candidate, dict):
            continue
        url = str(candidate.get("url", "")).strip()
        if not url:
            continue
        normalized.append(
            {
                "title": str(candidate.get("title") or "网页菜谱"),
                "url": url,
                "content": str(candidate.get("content") or "")[:1800],
                "score": candidate.get("score"),
            }
        )
    return normalized


@tool("web_search")
def web_search(query: str) -> str:
    """Search public recipe pages when the local recipe knowledge base has no match."""
    logger.info("Searching public web: query=%s", query)
    try:
        results = _normalize_results(_tavily.invoke(query))
        sources = []
        items = []
        for result in results:
            source_id = "web:" + hashlib.sha1(
                result["url"].encode("utf-8")
            ).hexdigest()[:12]
            relevance = result.get("score")
            if not isinstance(relevance, (int, float)):
                relevance = None
            elif relevance < 0 or relevance > 1:
                relevance = None

            items.append(
                {
                    "title": result["title"],
                    "content": result["content"],
                    "source_id": source_id,
                    "url": result["url"],
                }
            )
            sources.append(
                {
                    "id": source_id,
                    "source_type": "web",
                    "title": result["title"],
                    "reference": result["url"],
                    "relevance": relevance,
                }
            )

        return json.dumps(
            {
                "tool": "web_search",
                "query": query,
                "found": bool(items),
                "results": items,
                "sources": sources,
            },
            ensure_ascii=False,
        )
    except Exception as exc:
        logger.exception("Public web search failed")
        return json.dumps(
            {
                "tool": "web_search",
                "query": query,
                "found": False,
                "error": str(exc),
                "results": [],
                "sources": [],
            },
            ensure_ascii=False,
        )
