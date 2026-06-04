"""Agent Registry - defines personas, domains, and their configurations."""
from __future__ import annotations

import json
import logging
import os

from app.config import (
    TABLE_DECISION_TREES,
    TABLE_HR_TREES,
    TABLE_QUALITY_TREES,
    TABLE_SAFETY_TREES,
)

logger = logging.getLogger(__name__)

AGENTS = {
    "fire": {
        "id": "fire",
        "name": "Fire Assessment",
        "table": TABLE_DECISION_TREES,
        "icon": "fire",
        "color": "cyan",
        "greeting": (
            "I'm your **Fire Assessment Specialist**. I can evaluate whether proposed modifications "
            "to fire-rated products comply with EXAP extended application rules (EN 15269, BS 476-22).\n\n"
            "I cover: doors, partitions, glazing, ductwork, penetration seals, structural protection, and facades.\n\n"
            "**How can I help you today?**"
        ),
        "keywords": [
            "fire", "door", "fd30", "fd60", "fd90", "fd120", "exap", "partition", "glazing",
            "ductwork", "intumescent", "fire rating", "fire resistance", "facade", "penetration seal",
            "halspan", "lorient", "fire door", "fire rated", "leaf", "door leaf", "door height",
            "door width", "door thickness", "smoke seal", "fire test", "bs 476", "en 15269",
            "en 15725", "single leaf", "double leaf", "ironmongery", "letterplate", "vision panel",
            "overpanel", "fire stop", "damper", "fire curtain", "compartmentation", "30 minute",
            "60 minute", "90 minute", "120 minute",
        ],
        "examples": [
            "Assess a Halspan FD30 door height increase",
            "What is the max width for an FD60 single leaf?",
            "Find test evidence for fire doors",
        ],
    },
    "hr": {
        "id": "hr",
        "name": "HR Assistant",
        "table": TABLE_HR_TREES,
        "icon": "people",
        "color": "purple",
        "greeting": (
            "I'm your **HR Assistant**. I can help with employee onboarding, leave requests, "
            "grievance procedures, and general HR policy questions.\n\n"
            "**What do you need help with?**"
        ),
        "keywords": [
            "hr", "human resources", "onboarding", "leave", "holiday", "annual leave", "sick leave",
            "parental", "grievance", "disciplinary", "contract", "new starter", "employee", "payroll",
            "benefits", "maternity", "paternity", "probation", "appraisal", "performance review",
            "resignation", "redundancy", "notice period", "training", "induction", "absence",
            "work from home", "flexible working", "staff", "hire", "recruitment",
        ],
        "examples": [
            "Start a new employee onboarding",
            "Request annual leave",
            "Report a grievance",
        ],
    },
    "quality": {
        "id": "quality",
        "name": "Quality Manager",
        "table": TABLE_QUALITY_TREES,
        "icon": "clipboard",
        "color": "emerald",
        "greeting": (
            "I'm your **Quality Management Agent**. I can help you raise non-conformance reports, "
            "schedule audits, manage CAPA processes, and check ISO compliance.\n\n"
            "**What quality issue can I assist with?**"
        ),
        "keywords": [
            "quality", "ncr", "non-conformance", "nonconformance", "audit", "capa", "corrective action",
            "iso", "defect", "inspection", "qa", "qms", "compliance", "calibration", "general repair",
            "repair", "supplier", "customer complaint", "root cause", "documentation", "procedure",
            "sop", "specification", "tolerance", "measurement", "test certificate", "traceability",
            "batch", "production issue", "rework", "scrap", "deviation", "concession",
        ],
        "examples": [
            "Raise a non-conformance report",
            "Schedule an internal audit",
            "Create a CAPA for NCR-2024-045",
        ],
    },
    "safety": {
        "id": "safety",
        "name": "Health & Safety",
        "table": TABLE_SAFETY_TREES,
        "icon": "shield",
        "color": "amber",
        "greeting": (
            "I'm your **Health & Safety Agent**. I can help with incident reporting, risk assessments, "
            "COSHH evaluations, and PPE compliance checks.\n\n"
            "**What safety matter can I help with?**"
        ),
        "keywords": [
            "safety", "health and safety", "h&s", "incident", "near miss", "accident", "injury",
            "risk assessment", "coshh", "ppe", "hazard", "manual handling", "working at height",
            "first aid", "slip", "trip", "fall", "chemical", "asbestos", "noise", "vibration",
            "lone working", "fire drill", "evacuation", "toolbox talk", "method statement",
            "permit to work", "confined space", "scaffold", "dust", "fume",
        ],
        "examples": [
            "Report a near-miss incident",
            "Conduct a risk assessment",
            "COSHH evaluation for a chemical",
        ],
    },
}

DOMAIN_IDS = list(AGENTS.keys())


def get_agent(domain: str) -> dict | None:
    """Get agent config by domain ID."""
    return AGENTS.get(domain)


def detect_domain(text: str) -> str:
    """Detect which domain a free-form message belongs to.

    Uses keyword matching first. If no clear match, falls back to LLM classification.
    Always returns a domain (defaults to 'fire' for EXAP-related or unclear queries).
    """
    text_lower = text.lower()
    scores = {}
    for domain_id, agent in AGENTS.items():
        score = sum(1 for kw in agent["keywords"] if kw in text_lower)
        if score > 0:
            scores[domain_id] = score

    if scores:
        return max(scores, key=scores.get)

    # LLM-based fallback for ambiguous messages
    try:
        return _llm_classify_domain(text)
    except Exception as e:
        logger.warning(f"LLM domain classification failed: {e}")
        return "fire"


def _llm_classify_domain(text: str) -> str:
    """Use LLM to classify the domain when keywords don't match."""
    import requests

    token = os.environ.get("DATABRICKS_TOKEN", "")
    host = os.environ.get("DATABRICKS_HOST", "").rstrip("/")
    if not token or not host:
        return "fire"

    prompt = (
        "You are a domain classifier. Given a user message, classify it into exactly one of these domains:\n"
        "- fire: Anything about fire doors, fire rated products, EXAP rules, fire testing, passive fire protection, "
        "building elements (doors, partitions, walls, glazing, ductwork, facades, floors, penetrations)\n"
        "- hr: Human resources, employees, leave, hiring, onboarding, grievances, contracts, training\n"
        "- quality: Quality management, defects, audits, NCRs, repairs, CAPA, ISO, production issues\n"
        "- safety: Health & safety, incidents, accidents, risk, hazards, PPE, COSHH, chemicals\n\n"
        f"User message: \"{text}\"\n\n"
        "Respond with ONLY one word: fire, hr, quality, or safety. Nothing else."
    )

    resp = requests.post(
        f"{host}/serving-endpoints/databricks-meta-llama-3-3-70b-instruct/invocations",
        headers={"Authorization": f"Bearer {token}"},
        json={"messages": [{"role": "user", "content": prompt}], "max_tokens": 10, "temperature": 0.0},
        timeout=10,
    )
    if resp.status_code == 200:
        answer = resp.json()["choices"][0]["message"]["content"].strip().lower()
        if answer in DOMAIN_IDS:
            return answer
    return "fire"
