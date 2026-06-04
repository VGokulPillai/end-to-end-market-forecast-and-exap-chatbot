"""Gap Detection Service - Identify missing information from extracted fields.

Compares extracted fields against required EXAP schema, using LLM for
ambiguity detection and priority assignment.
"""
from __future__ import annotations

import json
import logging
import re
import uuid
from typing import Any

from app.services.llm_service import call_llm
from app.services.extraction_agent_service import EXAP_REQUIRED_FIELDS

logger = logging.getLogger(__name__)

CRITICAL_FIELDS = [
    "manufacturer", "fire_rating", "leaf_configuration",
    "baseline_height_mm", "baseline_width_mm", "baseline_thickness_mm",
    "proposed_modification",
]

IMPORTANT_FIELDS = [
    "core_material", "intumescent_seal", "product_reference",
    "proposed_height_mm", "proposed_width_mm",
]


def detect_gaps(extracted_fields: list[dict]) -> list[dict]:
    """Detect missing or ambiguous fields from extraction results.

    Args:
        extracted_fields: List of extracted field dicts with field_name, field_value, confidence

    Returns:
        List of gap dicts with field_name, reason, priority, follow_up_question
    """
    extracted_map = {}
    for f in extracted_fields:
        name = f.get("field_name", "")
        value = f.get("field_value", "")
        confidence = f.get("confidence", 0)
        if name and value:
            extracted_map[name] = {"value": value, "confidence": confidence}

    # Programmatic gap detection first
    gaps = []
    for field_def in EXAP_REQUIRED_FIELDS:
        field_name = field_def["name"]
        field_desc = field_def["description"]

        if field_name in extracted_map:
            entry = extracted_map[field_name]
            if entry["confidence"] < 0.6:
                gaps.append({
                    "gap_id": str(uuid.uuid4())[:8],
                    "field_name": field_name,
                    "reason": f"Value '{entry['value']}' extracted but with low confidence ({entry['confidence']:.0%}). Needs confirmation.",
                    "priority": "medium",
                    "current_value": entry["value"],
                    "status": "open",
                })
        else:
            priority = _assign_priority(field_name)
            if priority:
                gaps.append({
                    "gap_id": str(uuid.uuid4())[:8],
                    "field_name": field_name,
                    "reason": f"Required for EXAP assessment: {field_desc}",
                    "priority": priority,
                    "current_value": None,
                    "status": "open",
                })

    # LLM enrichment — generate follow-up questions
    if gaps:
        gaps = _enrich_gaps_with_llm(gaps, extracted_fields)

    return gaps


def detect_gaps_after_reply(
    existing_gaps: list[dict],
    new_fields: list[dict],
    all_fields: list[dict],
) -> list[dict]:
    """Re-evaluate gaps after customer reply provides new info.

    Args:
        existing_gaps: Previous gap list
        new_fields: Newly extracted fields from the reply
        all_fields: All extracted fields (old + new)

    Returns:
        Updated gap list with resolved gaps removed
    """
    new_field_names = {f["field_name"] for f in new_fields if f.get("field_value")}
    all_field_names = {f["field_name"] for f in all_fields if f.get("field_value") and f.get("confidence", 0) >= 0.6}

    updated_gaps = []
    for gap in existing_gaps:
        if gap["field_name"] in new_field_names or gap["field_name"] in all_field_names:
            gap["status"] = "resolved"
        updated_gaps.append(gap)

    return updated_gaps


def _assign_priority(field_name: str) -> str | None:
    """Assign priority based on field criticality."""
    if field_name in CRITICAL_FIELDS:
        return "high"
    if field_name in IMPORTANT_FIELDS:
        return "medium"
    if field_name in ("customer_name", "project_reference", "additional_notes"):
        return None  # Not required for assessment
    return "low"


def _enrich_gaps_with_llm(gaps: list[dict], extracted_fields: list[dict]) -> list[dict]:
    """Use LLM to generate natural follow-up questions for each gap."""
    gap_summary = "\n".join(
        f"- {g['field_name']} ({g['priority']} priority): {g['reason']}"
        for g in gaps[:10]
    )
    extracted_summary = "\n".join(
        f"- {f['field_name']}: {f['field_value']}"
        for f in extracted_fields[:10]
    )

    system_prompt = (
        "You are an EXAP fire door assessment specialist. "
        "Generate clear, professional follow-up questions for missing information."
    )
    user_prompt = (
        f"We are processing an EXAP fire door assessment request.\n\n"
        f"ALREADY EXTRACTED:\n{extracted_summary}\n\n"
        f"MISSING INFORMATION (gaps):\n{gap_summary}\n\n"
        f"For each gap, generate a concise, professional follow-up question "
        f"that a testing lab would ask a customer. Be specific — reference what "
        f"we already know to make questions contextual.\n\n"
        f"Return ONLY a JSON array:\n"
        f'[{{"field_name": "...", "follow_up_question": "..."}}]'
    )

    result = call_llm(system_prompt, user_prompt)
    if result:
        try:
            json_match = re.search(r'\[.*\]', result, re.DOTALL)
            if json_match:
                questions = json.loads(json_match.group())
                q_map = {q["field_name"]: q["follow_up_question"] for q in questions}
                for gap in gaps:
                    if gap["field_name"] in q_map:
                        gap["follow_up_question"] = q_map[gap["field_name"]]
                    else:
                        gap["follow_up_question"] = f"Could you please provide the {gap['field_name'].replace('_', ' ')}?"
        except Exception:
            for gap in gaps:
                gap.setdefault("follow_up_question", f"Please provide the {gap['field_name'].replace('_', ' ')}.")

    return gaps
