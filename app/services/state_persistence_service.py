"""Persist and restore LangGraph agent state to/from Unity Catalog.

State is stored as JSON in a UC table keyed by session_id. This enables:
- Multi-turn continuity across app restarts
- Conversation history for analytics
- State cleanup after conversation ends
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any, Optional

from app.config import TABLE_AGENT_STATE

logger = logging.getLogger(__name__)

# In-memory cache (hot path) — UC is the durable store
_state_cache: dict[str, dict[str, Any]] = {}


def _serialize_state(state: dict[str, Any]) -> str:
    """Convert state dict to JSON, stripping non-serializable fields."""
    safe = {}
    for key, val in state.items():
        if key == "messages":
            # Store messages as simple dicts
            msgs = []
            for m in (val or []):
                if hasattr(m, "content"):
                    msgs.append({"role": getattr(m, "type", "human"), "content": m.content})
                elif isinstance(m, dict):
                    msgs.append(m)
            safe["messages"] = msgs
        else:
            safe[key] = val
    return json.dumps(safe, default=str)


def _deserialize_state(json_str: str) -> dict[str, Any]:
    """Restore state from JSON, re-hydrating messages."""
    from langchain_core.messages import AIMessage, HumanMessage

    state = json.loads(json_str)
    # Re-hydrate messages
    raw_msgs = state.get("messages", [])
    hydrated = []
    for m in raw_msgs:
        if isinstance(m, dict):
            role = m.get("role", "human")
            content = m.get("content", "")
            if role in ("ai", "assistant"):
                hydrated.append(AIMessage(content=content))
            else:
                hydrated.append(HumanMessage(content=content))
    state["messages"] = hydrated
    return state


def save_state(session_id: str, state: dict[str, Any]) -> None:
    """Persist state to UC and in-memory cache."""
    _state_cache[session_id] = state

    try:
        from app.repositories.uc_repository import execute_sql

        state_json = _serialize_state(state).replace("'", "''")
        now = datetime.now(timezone.utc).isoformat()
        turn_count = state.get("turn_count", 0)
        intent = state.get("intent", "")
        overall_verdict = state.get("overall_verdict", "")

        sql = f"""
        MERGE INTO {TABLE_AGENT_STATE} AS target
        USING (SELECT '{session_id}' AS session_id) AS source
        ON target.session_id = source.session_id
        WHEN MATCHED THEN UPDATE SET
            state_json = '{state_json}',
            turn_count = {turn_count},
            last_intent = '{intent}',
            overall_verdict = '{overall_verdict or ""}',
            updated_at = '{now}'
        WHEN NOT MATCHED THEN INSERT (session_id, state_json, turn_count, last_intent, overall_verdict, created_at, updated_at, is_active)
        VALUES ('{session_id}', '{state_json}', {turn_count}, '{intent}', '{overall_verdict or ""}', '{now}', '{now}', true)
        """
        execute_sql(sql)
    except Exception as e:
        logger.warning("Failed to persist state to UC: %s", e)


def load_state(session_id: str) -> Optional[dict[str, Any]]:
    """Load state from cache or UC."""
    # Check cache first
    if session_id in _state_cache:
        return _state_cache[session_id]

    # Try UC
    try:
        from app.repositories.uc_repository import execute_sql

        sql = f"SELECT state_json FROM {TABLE_AGENT_STATE} WHERE session_id = '{session_id}' AND is_active = true"
        rows = execute_sql(sql)
        if rows:
            state_json = rows[0].get("state_json", "")
            if state_json:
                state = _deserialize_state(state_json)
                _state_cache[session_id] = state
                return state
    except Exception as e:
        logger.warning("Failed to load state from UC: %s", e)

    return None


def end_conversation(session_id: str) -> None:
    """Mark a conversation as ended — clears active flag in UC and removes from cache."""
    _state_cache.pop(session_id, None)

    try:
        from app.repositories.uc_repository import execute_sql

        now = datetime.now(timezone.utc).isoformat()
        sql = f"""
        UPDATE {TABLE_AGENT_STATE}
        SET is_active = false, updated_at = '{now}'
        WHERE session_id = '{session_id}'
        """
        execute_sql(sql)
    except Exception as e:
        logger.warning("Failed to end conversation in UC: %s", e)


def create_state_table() -> None:
    """Create the agent state table in UC if it doesn't exist."""
    try:
        from app.repositories.uc_repository import execute_sql

        sql = f"""
        CREATE TABLE IF NOT EXISTS {TABLE_AGENT_STATE} (
            session_id STRING NOT NULL,
            state_json STRING,
            turn_count INT DEFAULT 0,
            last_intent STRING,
            overall_verdict STRING,
            created_at STRING,
            updated_at STRING,
            is_active BOOLEAN DEFAULT true
        )
        """
        execute_sql(sql)
        logger.info("Agent state table ready: %s", TABLE_AGENT_STATE)
    except Exception as e:
        logger.warning("Failed to create state table: %s", e)
