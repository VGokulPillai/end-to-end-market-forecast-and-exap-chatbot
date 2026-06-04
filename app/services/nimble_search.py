"""Nimble Web Search Service - Deep web extraction and search for AI agents.

Uses Nimble SDK REST API for real-time web search with deep content extraction.
Complements Tavily with deeper page-level extraction capabilities.
"""
from __future__ import annotations

import logging
import os
from typing import Any, Optional

import requests

logger = logging.getLogger(__name__)

NIMBLE_API_KEY = os.environ.get(
    "NIMBLE_API_KEY",
    "6ce8388ddb7d4e3c839351500603ecb7cd94cae78d794df3bb70c0713374afcb"
)
NIMBLE_SEARCH_URL = "https://sdk.nimbleway.com/v1/search"
NIMBLE_EXTRACT_URL = "https://sdk.nimbleway.com/v1/extract"


def search(query: str, max_results: int = 5, search_depth: str = "lite",
           focus: str = "news", time_range: str = "week") -> dict:
    """Search the web using Nimble's Web Search Agents.

    Args:
        query: Search query string
        max_results: Number of results (1-100)
        search_depth: "lite" (snippets), "fast" (rich), "deep" (full page)
        focus: "general", "news", "academic", "shopping"
        time_range: "hour", "day", "week", "month", "year"

    Returns:
        Dict with results list and metadata
    """
    try:
        resp = requests.post(
            NIMBLE_SEARCH_URL,
            headers={
                "Authorization": f"Bearer {NIMBLE_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "query": query,
                "max_results": max_results,
                "search_depth": search_depth,
                "focus": focus,
                "time_range": time_range,
            },
            timeout=12,
        )
        if resp.status_code == 200:
            data = resp.json()
            results = data.get("results", [])
            return {
                "results": results,
                "query": query,
                "source": "Nimble Web Search",
                "count": len(results),
            }
        logger.warning("Nimble returned %d: %s", resp.status_code, resp.text[:150])
    except requests.Timeout:
        logger.warning("Nimble search timed out for: %s", query[:50])
    except Exception as e:
        logger.warning("Nimble search failed: %s", e)

    return {"results": [], "query": query, "source": "nimble_error", "count": 0}


def search_news(query: str, max_results: int = 5, time_range: str = "week") -> dict:
    """Search specifically for news articles."""
    return search(query, max_results=max_results, focus="news", time_range=time_range)


def search_deep(query: str, max_results: int = 3) -> dict:
    """Deep search with full page extraction for detailed analysis."""
    return search(query, max_results=max_results, search_depth="deep", focus="general")


def extract_url(url: str) -> Optional[str]:
    """Extract main content from a specific URL."""
    try:
        resp = requests.post(
            NIMBLE_EXTRACT_URL,
            headers={
                "Authorization": f"Bearer {NIMBLE_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "url": url,
                "render": False,
            },
            timeout=15,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data.get("content", "") or data.get("text", "")
        logger.warning("Nimble extract returned %d", resp.status_code)
    except Exception as e:
        logger.warning("Nimble extract failed: %s", e)
    return None


def search_market_deep(market_name: str, segment: str, clients: list[str]) -> list[dict]:
    """Deep search for a specific market with Element Warwick context."""
    client_str = ", ".join(clients[:3]) if clients else ""
    queries = [
        f"{market_name} {segment} testing certification news",
        f"Element Materials Technology {client_str} {market_name}",
    ]

    all_results = []
    for q in queries:
        result = search_news(q, max_results=3, time_range="month")
        for r in result.get("results", []):
            all_results.append({
                "title": r.get("title", ""),
                "content": r.get("content", r.get("snippet", ""))[:300],
                "url": r.get("url", ""),
                "source": _extract_source(r.get("url", "")),
                "published_date": r.get("published_date", r.get("date", "")),
            })

    return all_results


def _extract_source(url: str) -> str:
    """Extract readable source name from URL."""
    if not url:
        return "Web"
    domain = url.split("//")[-1].split("/")[0].replace("www.", "")
    sources = {
        "bbc.co.uk": "BBC News", "bbc.com": "BBC News",
        "reuters.com": "Reuters", "ft.com": "Financial Times",
        "bloomberg.com": "Bloomberg", "cnbc.com": "CNBC",
        "theguardian.com": "The Guardian", "nytimes.com": "NY Times",
        "flightglobal.com": "FlightGlobal", "aviationweek.com": "Aviation Week",
    }
    for key, name in sources.items():
        if key in domain:
            return name
    parts = domain.split(".")
    return parts[0].capitalize() if parts else "Web"
