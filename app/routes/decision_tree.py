"""Decision Tree API - structured assessment flow endpoints with multi-domain support."""
from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.services.decision_tree_service import (
    get_tree_state,
    list_all_nodes,
    respond_to_node,
    start_tree_session,
)
from app.services.agent_registry import AGENTS, DOMAIN_IDS, detect_domain

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/tree", tags=["decision-tree"])


class TreeRespondRequest(BaseModel):
    user_input: str


class DomainDetectRequest(BaseModel):
    text: str


# ============================================================
# Agent Registry Endpoints
# ============================================================

@router.get("/agents")
async def list_agents():
    """List all available agent domains with their personas."""
    agents_out = []
    for domain_id in DOMAIN_IDS:
        agent = AGENTS[domain_id]
        agents_out.append({
            "id": agent["id"],
            "name": agent["name"],
            "icon": agent["icon"],
            "color": agent["color"],
            "greeting": agent["greeting"],
            "examples": agent.get("examples", []),
        })
    return {"agents": agents_out}


@router.post("/detect-domain")
async def detect_domain_endpoint(request: DomainDetectRequest):
    """Auto-detect which domain a user message belongs to. Always returns a domain."""
    domain = detect_domain(request.text)
    return {"domain": domain, "agent": AGENTS.get(domain)}


# ============================================================
# Tree Session Endpoints
# ============================================================

@router.post("/start")
async def start_tree(
    domain: str = Query("fire"),
    category: Optional[str] = Query(None),
):
    """Start a new decision tree session for a given domain.

    Optionally pass a category to skip the root selection.
    """
    if domain not in DOMAIN_IDS:
        return {"error": f"Unknown domain '{domain}'. Available: {DOMAIN_IDS}"}
    result = start_tree_session(domain=domain, category=category)
    return result


@router.post("/respond/{session_id}")
async def respond(session_id: str, request: TreeRespondRequest):
    """Submit a response to the current tree node and get the next node."""
    result = respond_to_node(session_id, request.user_input)
    return result


@router.get("/state/{session_id}")
async def get_state(session_id: str):
    """Get the current state of a tree session."""
    state = get_tree_state(session_id)
    if not state:
        return {"error": "Session not found", "session_id": session_id}
    return state


@router.get("/nodes")
async def list_nodes(
    domain: str = Query("fire"),
    category: Optional[str] = Query(None),
):
    """List all tree nodes for a domain, optionally filtered by category."""
    if domain not in DOMAIN_IDS:
        return {"error": f"Unknown domain '{domain}'. Available: {DOMAIN_IDS}"}

    all_nodes = list_all_nodes(domain)
    if category:
        all_nodes = [n for n in all_nodes if n.get("category") == category or n.get("category") == "all"]
    return {"domain": domain, "nodes": all_nodes, "count": len(all_nodes)}
