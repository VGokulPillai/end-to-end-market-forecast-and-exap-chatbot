"""LangGraph StateGraph definition for the EXAP assessment agent."""
from __future__ import annotations

import logging
import uuid
from typing import Any

from langchain_core.messages import HumanMessage
from langgraph.graph import END, StateGraph

from app.agent.nodes import (
    compare_node,
    evaluate_node,
    evidence_node,
    extract_node,
    extraction_node,
    followup_node,
    qa_node,
    report_node,
    router_node,
    tree_node,
    verdict_node,
)
from app.agent.state import AssessmentState

logger = logging.getLogger(__name__)


def _route_after_router(state: AssessmentState) -> str:
    """Conditional edge: decide next node after router classifies intent."""
    intent = state.get("intent", "qa")
    if intent == "tree":
        return "tree"
    elif intent == "handoff":
        return "end_with_response"
    elif intent in ("assessment", "follow_up"):
        return "extract"
    elif intent == "extraction":
        return "extraction"
    elif intent == "evidence":
        return "evidence"
    elif intent == "report":
        return "report"
    else:
        return "qa"


def _route_after_extract(state: AssessmentState) -> str:
    """Conditional edge: after extraction, check if we have enough to compare or need follow-up."""
    missing = state.get("missing_params", [])
    baseline = state.get("baseline")
    proposed = state.get("proposed")

    if not baseline:
        return "followup"

    has_baseline_dims = baseline.get("height_mm") and baseline.get("width_mm")
    has_proposed = proposed and (
        proposed.get("height_mm") or proposed.get("width_mm") or proposed.get("thickness_mm")
    )

    if has_baseline_dims and has_proposed and not missing:
        return "compare"

    return "followup"


def _route_after_compare(state: AssessmentState) -> str:
    """After comparison, always evaluate rules."""
    return "evaluate"


def _route_after_evaluate(state: AssessmentState) -> str:
    """After evaluation, produce verdict."""
    return "verdict"


def _pass_through_node(state: AssessmentState) -> dict[str, Any]:
    """Pass-through node for responses already set by the router (e.g., handoff)."""
    return {}


def build_graph() -> StateGraph:
    """Build and compile the multi-domain assessment LangGraph."""
    graph = StateGraph(AssessmentState)

    # Add nodes
    graph.add_node("router", router_node)
    graph.add_node("extract", extract_node)
    graph.add_node("extraction", extraction_node)
    graph.add_node("compare", compare_node)
    graph.add_node("evaluate", evaluate_node)
    graph.add_node("verdict", verdict_node)
    graph.add_node("followup", followup_node)
    graph.add_node("qa", qa_node)
    graph.add_node("evidence", evidence_node)
    graph.add_node("report", report_node)
    graph.add_node("tree", tree_node)
    graph.add_node("end_with_response", _pass_through_node)

    # Entry point
    graph.set_entry_point("router")

    # Conditional edges from router
    graph.add_conditional_edges("router", _route_after_router, {
        "tree": "tree",
        "end_with_response": "end_with_response",
        "extract": "extract",
        "extraction": "extraction",
        "evidence": "evidence",
        "report": "report",
        "qa": "qa",
    })

    # After extraction: either compare or ask follow-up
    graph.add_conditional_edges("extract", _route_after_extract, {
        "compare": "compare",
        "followup": "followup",
    })

    # Linear: compare -> evaluate -> verdict -> END
    graph.add_edge("compare", "evaluate")
    graph.add_edge("evaluate", "verdict")
    graph.add_edge("verdict", END)

    # Terminal nodes
    graph.add_edge("followup", END)
    graph.add_edge("qa", END)
    graph.add_edge("extraction", END)
    graph.add_edge("evidence", END)
    graph.add_edge("report", END)
    graph.add_edge("tree", END)
    graph.add_edge("end_with_response", END)

    return graph.compile()


# Singleton compiled graph
_compiled_graph = None


def get_graph():
    """Get or create the compiled graph (singleton)."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def invoke_agent(
    message: str,
    session_id: str | None = None,
    existing_state: dict[str, Any] | None = None,
    domain: str | None = None,
) -> dict[str, Any]:
    """Invoke the LangGraph agent with a user message.

    Args:
        message: The user's message text.
        session_id: Optional session ID for continuity.
        existing_state: Optional previous state to continue from.
        domain: Optional domain to set as active (fire, hr, quality, safety).

    Returns:
        Updated state dict with response_text, follow_ups, assessment_snapshot, etc.
    """
    graph = get_graph()

    if not session_id:
        session_id = str(uuid.uuid4())

    if existing_state:
        state = {**existing_state}
        state["messages"] = state.get("messages", []) + [HumanMessage(content=message)]
        state["turn_count"] = state.get("turn_count", 0) + 1
        if domain:
            state["active_domain"] = domain
    else:
        state = {
            "messages": [HumanMessage(content=message)],
            "session_id": session_id,
            "baseline": None,
            "proposed": None,
            "missing_params": [],
            "comparison": None,
            "verdicts": [],
            "overall_verdict": None,
            "evidence": [],
            "follow_ups": [],
            "intent": "",
            "turn_count": 1,
            "response_text": "",
            "assessment_snapshot": None,
            "tree_session": None,
            "active_domain": domain or "fire",
            "handoff_domain": None,
        }

    try:
        result = graph.invoke(state)
        return result
    except Exception as e:
        logger.error("Graph invocation failed: %s", e)
        return {
            **state,
            "response_text": (
                "I'm here to help. Please select a domain agent or describe your issue."
            ),
            "assessment_snapshot": None,
        }
