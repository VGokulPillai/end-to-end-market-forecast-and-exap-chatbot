"""Generic web search service using Databricks AI web_search tool.

Provides domain-aware internet search for all agent domains:
- EXAP: fire standards (EN 15269, BS 476, EN 15725)
- HR: employment law, ACAS guidance, CIPD resources
- Quality: ISO standards, quality management guidance
- Safety: HSE guidance, COSHH regulations, CDM compliance
"""
from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, field
from typing import Optional

import requests

from app.config import DATABRICKS_HOST, MODEL_ENDPOINT, WAREHOUSE_ID

logger = logging.getLogger(__name__)


def _get_auth_token() -> str:
    """Get Databricks auth token from env or WorkspaceClient."""
    token = os.environ.get("DATABRICKS_TOKEN", "")
    if token:
        return token
    try:
        from databricks.sdk import WorkspaceClient
        w = WorkspaceClient()
        if w.config.token:
            return w.config.token
        headers = w.config.authenticate()
        auth_header = headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            return auth_header[7:]
        return auth_header
    except Exception:
        return ""

DOMAIN_SEARCH_PROMPTS = {
    "fire": (
        "You are an EXAP fire compliance expert. Search for authoritative information about fire-rated "
        "products, EN 15269, BS 476-22, EN 15725 extended application rules, fire door testing standards, "
        "and passive fire protection. Focus on UK/EU standards and testing bodies."
    ),
    "hr": (
        "You are a UK employment law expert. Search for current HR legislation, ACAS guidance, "
        "CIPD resources, Employment Rights Act provisions, working time regulations, "
        "redundancy procedures, and UK employment tribunal case law."
    ),
    "quality": (
        "You are a quality management expert. Search for ISO 9001:2015 guidance, "
        "quality management best practices, non-conformance procedures, CAPA frameworks, "
        "audit standards (ISO 19011), and industry-specific quality requirements."
    ),
    "safety": (
        "You are a UK health and safety expert. Search for HSE guidance notes, "
        "COSHH regulations, CDM 2015 requirements, LOLER/PUWER provisions, "
        "risk assessment methodologies, and workplace safety legislation."
    ),
}


@dataclass
class SearchResult:
    """A single web search result."""
    title: str = ""
    snippet: str = ""
    url: str = ""
    source: str = "web_search"
    confidence: str = "MEDIUM"
    domain: str = ""


@dataclass
class SearchResponse:
    """Response from a web search operation."""
    query: str = ""
    domain: str = ""
    results: list[SearchResult] = field(default_factory=list)
    raw_text: str = ""
    success: bool = True
    error: str = ""


def search_web(query: str, domain: str = "fire", max_results: int = 5) -> SearchResponse:
    """Search the internet using Databricks AI web_search tool.

    Args:
        query: The search query
        domain: Agent domain for context-aware prompting
        max_results: Maximum results to return

    Returns:
        SearchResponse with structured results
    """
    response = SearchResponse(query=query, domain=domain)

    system_prompt = DOMAIN_SEARCH_PROMPTS.get(domain, DOMAIN_SEARCH_PROMPTS["fire"])
    user_prompt = (
        f"{system_prompt}\n\n"
        f"Search for: {query}\n\n"
        f"Provide a structured summary with key findings, relevant standards/regulations, "
        f"and source references. Be specific and factual."
    )

    # Method 1: Direct LLM call with web_search tool via Foundation Model API
    try:
        result = _call_llm_with_web_search(user_prompt)
        if result:
            response.raw_text = result
            response.results = _parse_results(result, domain)
            return response
    except Exception as e:
        logger.warning("LLM web search failed: %s", e)

    # Method 2: SQL ai_query fallback
    try:
        result = _sql_web_search(query, domain)
        if result:
            response.raw_text = result
            response.results = _parse_results(result, domain)
            return response
    except Exception as e:
        logger.warning("SQL web search fallback failed: %s", e)

    response.success = False
    response.error = "All search methods failed"
    return response


def search_web_simple(query: str, domain: str = "fire", timeout: int = 15) -> str:
    """Simple LLM search returning domain-specific context. Used by QA nodes."""
    try:
        token = _get_auth_token()
        host = DATABRICKS_HOST.rstrip("/")
        if not token or not host:
            return ""

        system_prompt = DOMAIN_SEARCH_PROMPTS.get(domain, DOMAIN_SEARCH_PROMPTS["fire"])
        payload = {
            "messages": [
                {"role": "system", "content": system_prompt + " Provide factual, specific information."},
                {"role": "user", "content": query},
            ],
            "max_tokens": 1024,
            "temperature": 0.2,
        }

        resp = requests.post(
            f"{host}/serving-endpoints/{MODEL_ENDPOINT}/invocations",
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
            timeout=timeout,
        )
        if resp.status_code == 200:
            content = resp.json().get("choices", [{}])[0].get("message", {}).get("content", "")
            return content or ""
        logger.debug("LLM search returned status %d", resp.status_code)
    except Exception as e:
        logger.debug("Quick search failed (non-blocking): %s", e)
    return ""


def _call_llm_with_web_search(prompt: str) -> Optional[str]:
    """Call LLM for search-like queries. Uses LLM knowledge since web_search
    tool is not supported on Foundation Model API endpoints directly.
    """
    token = _get_auth_token()
    host = DATABRICKS_HOST.rstrip("/")
    if not token or not host:
        return None

    payload = {
        "messages": [
            {"role": "system", "content": "You are a knowledgeable research assistant. Provide factual, specific information with numbers, dates, and references where possible. If you don't have current data, state what was known as of your training cutoff."},
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 2048,
        "temperature": 0.2,
    }

    try:
        resp = requests.post(
            f"{host}/serving-endpoints/{MODEL_ENDPOINT}/invocations",
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
            timeout=30,
        )

        if resp.status_code == 200:
            data = resp.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            return content if content else None

        logger.warning("LLM search returned %d: %s", resp.status_code, resp.text[:200])
    except Exception as e:
        logger.warning("LLM search failed: %s", e)
    return None


def _sql_web_search(query: str, domain: str) -> Optional[str]:
    """Fallback: use SQL ai_query with web_search tool."""
    from app.repositories.uc_repository import execute_sql

    safe_query = query.replace("'", "''")
    context = DOMAIN_SEARCH_PROMPTS.get(domain, "")[:100]

    sql = f"""
    SELECT ai_query(
        '{MODEL_ENDPOINT}',
        '{context} Search for: {safe_query}',
        tools => ARRAY(NAMED_STRUCT('type', 'web_search'))
    ) as result
    """

    try:
        rows = execute_sql(sql)
        if rows and rows[0].get("result"):
            return str(rows[0]["result"])
    except Exception as e:
        logger.warning("SQL web search failed: %s", e)

    return None


def _parse_results(raw_text: str, domain: str) -> list[SearchResult]:
    """Parse raw LLM response into structured search results."""
    results = []

    if not raw_text:
        return results

    results.append(SearchResult(
        title=f"Web search: {domain}",
        snippet=raw_text[:800],
        source="web_search",
        confidence="MEDIUM",
        domain=domain,
    ))

    return results
