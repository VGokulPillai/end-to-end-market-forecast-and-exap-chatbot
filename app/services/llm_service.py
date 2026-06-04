"""LLM service wrapping Databricks Foundation Model API."""
from __future__ import annotations

import json
import logging
from typing import Any, Optional

import requests

from app.config import (
    DATABRICKS_HOST,
    LLM_MAX_TOKENS,
    LLM_TEMPERATURE,
    MODEL_ENDPOINT,
)

logger = logging.getLogger(__name__)


def _get_token() -> str:
    """Get Databricks auth token from environment or SDK.
    
    In Databricks Apps, the token is obtained via WorkspaceClient which
    uses the app's service principal credentials automatically.
    """
    import os

    token = os.environ.get("DATABRICKS_TOKEN", "")
    if token:
        return token

    try:
        from databricks.sdk import WorkspaceClient
        w = WorkspaceClient()
        # Try config.token first (set for PAT/OAuth)
        if w.config.token:
            return w.config.token
        # For Databricks Apps, use the config's authenticate method
        headers = w.config.authenticate()
        auth_header = headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            return auth_header[7:]
        return auth_header
    except Exception as e:
        logger.warning("Failed to get SDK token: %s", e)
        return ""


def call_llm(
    system_prompt: str,
    user_prompt: str,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    json_mode: bool = False,
) -> str:
    """Call LLM endpoint and return the text response."""
    temp = temperature if temperature is not None else LLM_TEMPERATURE
    tokens = max_tokens if max_tokens is not None else LLM_MAX_TOKENS

    host = DATABRICKS_HOST.rstrip("/")
    url = f"{host}/serving-endpoints/{MODEL_ENDPOINT}/invocations"
    token = _get_token()

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    payload: dict[str, Any] = {
        "messages": messages,
        "temperature": temp,
        "max_tokens": tokens,
    }

    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        logger.error("LLM call failed: %s", e)
        return ""


def call_llm_json(
    system_prompt: str,
    user_prompt: str,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
) -> dict[str, Any]:
    """Call LLM and parse the response as JSON."""
    raw = call_llm(
        system_prompt,
        user_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        json_mode=True,
    )
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        clean = raw.strip()
        if clean.startswith("```"):
            lines = clean.split("\n")
            lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            clean = "\n".join(lines)
        try:
            return json.loads(clean)
        except json.JSONDecodeError:
            logger.warning("Failed to parse LLM JSON response: %s", raw[:200])
            return {}
