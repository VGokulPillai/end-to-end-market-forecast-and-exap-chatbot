"""Tavily Web Search Service - Real-time internet search for current news and data.

Uses Tavily API for live web search, extraction, and content retrieval.
Returns actual current news, not LLM training data.
"""
from __future__ import annotations

import json
import logging
import os
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Optional

import requests

logger = logging.getLogger(__name__)

TAVILY_API_KEY = os.environ.get(
    "TAVILY_API_KEY",
    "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"
)
TAVILY_SEARCH_URL = "https://api.tavily.com/search"
TAVILY_EXTRACT_URL = "https://api.tavily.com/extract"

_executor = ThreadPoolExecutor(max_workers=8)


def search_web(query: str, max_results: int = 5, search_depth: str = "basic", topic: str = "news") -> dict:
    """Search the live web using Tavily API.
    
    Args:
        query: Search query
        max_results: Number of results (1-10)
        search_depth: "basic" or "advanced"
        topic: "general" or "news"
    
    Returns:
        Dict with results, answer, and metadata
    """
    try:
        resp = requests.post(
            TAVILY_SEARCH_URL,
            json={
                "api_key": TAVILY_API_KEY,
                "query": query,
                "max_results": max_results,
                "search_depth": search_depth,
                "topic": topic,
                "include_answer": True,
                "include_raw_content": False,
            },
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            return {
                "answer": data.get("answer", ""),
                "results": data.get("results", []),
                "query": query,
                "source": "Tavily Live Search",
            }
        logger.warning("Tavily returned %d: %s", resp.status_code, resp.text[:100])
    except Exception as e:
        logger.warning("Tavily search failed: %s", e)

    return {"answer": "", "results": [], "query": query, "source": "error"}


def search_news(query: str, max_results: int = 5) -> dict:
    """Search for current news specifically."""
    return search_web(query, max_results=max_results, topic="news")


def search_market_news(market_name: str, segment: str) -> list[dict]:
    """Search for current news about a specific market sector."""
    queries = [
        f"{market_name} {segment} latest news 2025 2026",
        f"Element Materials Technology {market_name} testing",
    ]

    all_results = []
    for q in queries:
        result = search_web(q, max_results=3, topic="news")
        all_results.extend(result.get("results", []))

    return all_results


def search_element_warwick_news(market_id: str, market_name: str, clients: list[str]) -> list[dict]:
    """Search for news events affecting Element Warwick in a specific market.
    Returns structured events with real sources and URLs.
    """
    client_str = ", ".join(clients[:3])
    query = f"{market_name} {client_str} testing certification news 2025 2026"

    result = search_web(query, max_results=4, topic="news")
    events = []

    for r in result.get("results", []):
        events.append({
            "title": r.get("title", ""),
            "text": r.get("content", "")[:200],
            "url": r.get("url", ""),
            "source": _extract_source_name(r.get("url", "")),
            "published_date": r.get("published_date", ""),
            "score": r.get("score", 0),
        })

    return events


def search_concurrent_markets(markets: list[dict]) -> dict[str, list[dict]]:
    """Search all markets concurrently for latest news."""
    futures = {}
    for market in markets:
        clients = []
        futures[market["id"]] = _executor.submit(
            search_element_warwick_news,
            market["id"],
            market["name"],
            clients,
        )

    results = {}
    for market_id, future in futures.items():
        try:
            results[market_id] = future.result(timeout=20)
        except Exception as e:
            logger.warning("Market search failed for %s: %s", market_id, e)
            results[market_id] = []

    return results


def extract_url_content(url: str) -> Optional[str]:
    """Extract main content from a URL using Tavily Extract."""
    try:
        resp = requests.post(
            TAVILY_EXTRACT_URL,
            json={
                "api_key": TAVILY_API_KEY,
                "urls": [url],
            },
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            results = data.get("results", [])
            if results:
                return results[0].get("raw_content", "")[:2000]
    except Exception as e:
        logger.warning("Tavily extract failed: %s", e)
    return None


def _extract_source_name(url: str) -> str:
    """Extract readable source name from URL."""
    if not url:
        return "Web"
    domain = url.split("//")[-1].split("/")[0].replace("www.", "")
    source_map = {
        "bbc.co.uk": "BBC News",
        "bbc.com": "BBC News",
        "reuters.com": "Reuters",
        "ft.com": "Financial Times",
        "bloomberg.com": "Bloomberg",
        "cnbc.com": "CNBC",
        "theguardian.com": "The Guardian",
        "nytimes.com": "NY Times",
        "wsj.com": "Wall Street Journal",
        "flightglobal.com": "FlightGlobal",
        "aviationweek.com": "Aviation Week",
        "airbus.com": "Airbus",
        "boeing.com": "Boeing",
        "gov.uk": "UK Gov",
        "eur-lex.europa.eu": "EU Law",
        "hse.gov.uk": "HSE",
    }
    for key, name in source_map.items():
        if key in domain:
            return name
    return domain.split(".")[0].capitalize()
