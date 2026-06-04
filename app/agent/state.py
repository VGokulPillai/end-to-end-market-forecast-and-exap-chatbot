"""LangGraph state schema for the EXAP assessment agent."""
from __future__ import annotations

from typing import Any, Optional, TypedDict

from langgraph.graph import add_messages
from typing_extensions import Annotated


class AssessmentState(TypedDict):
    """State passed through the LangGraph assessment graph.

    Each field is updated by the node that produces it.
    `messages` uses the LangGraph add_messages reducer for append semantics.
    """

    messages: Annotated[list, add_messages]
    session_id: str
    baseline: Optional[dict[str, Any]]
    proposed: Optional[dict[str, Any]]
    missing_params: list[str]
    comparison: Optional[dict[str, Any]]
    verdicts: list[dict[str, Any]]
    overall_verdict: Optional[str]
    evidence: list[dict[str, Any]]
    follow_ups: list[dict[str, Any]]
    intent: str
    turn_count: int
    response_text: str
    assessment_snapshot: Optional[dict[str, Any]]
    tree_session: Optional[dict[str, Any]]
    active_domain: Optional[str]
    handoff_domain: Optional[str]
