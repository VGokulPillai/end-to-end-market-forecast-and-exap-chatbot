"""Extraction Agent Service - LLM-powered field extraction from raw document text.

Extracts structured EXAP assessment fields from uploaded documents, emails, and notes.
Handles multi-document fusion and returns confidence-scored fields.
"""
from __future__ import annotations

import json
import logging
import re
import uuid
from typing import Any

from app.services.llm_service import call_llm

logger = logging.getLogger(__name__)

EXAP_REQUIRED_FIELDS = [
    {"name": "manufacturer", "description": "Door manufacturer/brand (e.g. Halspan, Premdor, Jeld-Wen)"},
    {"name": "product_reference", "description": "Product model or reference name"},
    {"name": "fire_rating", "description": "Fire rating classification (e.g. FD30, FD60, FD90)"},
    {"name": "leaf_configuration", "description": "Single leaf or double leaf"},
    {"name": "baseline_height_mm", "description": "Tested/certified baseline height in mm"},
    {"name": "baseline_width_mm", "description": "Tested/certified baseline width in mm"},
    {"name": "baseline_thickness_mm", "description": "Tested/certified baseline thickness in mm"},
    {"name": "core_material", "description": "Door core material (e.g. solid timber, particleboard, honeycomb)"},
    {"name": "intumescent_seal", "description": "Seal dimensions (e.g. 15mm x 4mm) and type"},
    {"name": "glazing", "description": "Glazing details if applicable (type, size, fire-rated?)"},
    {"name": "hardware", "description": "Hardware specifications (hinges, locks, closers)"},
    {"name": "proposed_modification", "description": "What change is being proposed (increase height, add glazing, etc.)"},
    {"name": "proposed_height_mm", "description": "Proposed new height in mm (if height change)"},
    {"name": "proposed_width_mm", "description": "Proposed new width in mm (if width change)"},
    {"name": "proposed_thickness_mm", "description": "Proposed new thickness in mm (if thickness change)"},
    {"name": "test_standard", "description": "Applicable test standard (EN 15269, BS 476-22, EN 1634)"},
    {"name": "customer_name", "description": "Customer/requestor name or company"},
    {"name": "project_reference", "description": "Project name or reference number"},
    {"name": "additional_notes", "description": "Any other relevant information"},
]


def extract_from_documents(documents: list[dict]) -> dict:
    """Extract EXAP fields from one or more documents.

    Args:
        documents: List of dicts with keys 'filename', 'raw_text', 'source_type'

    Returns:
        Dict with 'extracted_fields', 'raw_summary', 'document_count'
    """
    if not documents:
        return {"extracted_fields": [], "raw_summary": "", "document_count": 0}

    combined_text = _build_combined_text(documents)
    fields_schema = "\n".join(
        f"- {f['name']}: {f['description']}" for f in EXAP_REQUIRED_FIELDS
    )

    system_prompt = (
        "You are an expert EXAP fire door assessment data extraction specialist. "
        "Your task is to extract structured fields from customer documents, emails, and specifications. "
        "Be thorough — extract every piece of relevant information even if implied. "
        "Do NOT invent information that is not present in the source text."
    )

    user_prompt = (
        f"Extract all relevant EXAP fire door assessment fields from these documents.\n\n"
        f"DOCUMENTS:\n{combined_text}\n\n"
        f"FIELDS TO EXTRACT:\n{fields_schema}\n\n"
        f"RULES:\n"
        f"- Extract ONLY information that is explicitly stated or clearly implied\n"
        f"- For each field, include the exact source quote as evidence\n"
        f"- Assign confidence: 0.9+ for explicit values, 0.7-0.89 for implied, below 0.7 for uncertain\n"
        f"- If a value is mentioned as 'TBD', 'to be confirmed', or uncertain, still extract it but with low confidence\n"
        f"- Combine information across multiple documents if they refer to the same assessment\n\n"
        f"Return ONLY a JSON array:\n"
        f'[{{"field_name": "manufacturer", "field_value": "Halspan", "confidence": 0.95, '
        f'"source_evidence": "exact quote from document"}}]\n\n'
        f"Extract all fields you can find:"
    )

    result = call_llm(system_prompt, user_prompt)
    extracted = _parse_extraction_result(result)

    return {
        "extracted_fields": extracted,
        "raw_summary": combined_text[:2000],
        "document_count": len(documents),
    }


def extract_from_reply(reply_text: str, existing_fields: list[dict], gaps: list[dict]) -> list[dict]:
    """Extract additional fields from a customer reply, filling gaps.

    Args:
        reply_text: The customer's reply text
        existing_fields: Already extracted fields
        gaps: Known gaps to fill

    Returns:
        List of newly extracted fields from the reply
    """
    existing_summary = "\n".join(
        f"- {f['field_name']}: {f['field_value']} (confidence: {f.get('confidence', 0)})"
        for f in existing_fields
    )
    gaps_summary = "\n".join(
        f"- {g['field_name']}: {g.get('reason', 'Missing')}"
        for g in gaps
    )

    system_prompt = (
        "You are an EXAP extraction specialist. A customer has replied with additional information. "
        "Extract the new data that fills the identified gaps."
    )

    user_prompt = (
        f"ALREADY EXTRACTED:\n{existing_summary}\n\n"
        f"KNOWN GAPS:\n{gaps_summary}\n\n"
        f"CUSTOMER REPLY:\n{reply_text}\n\n"
        f"Extract any NEW fields from the reply that fill the gaps above. "
        f"Do NOT re-extract fields that already have values unless the reply provides a correction.\n\n"
        f"Return ONLY a JSON array:\n"
        f'[{{"field_name": "...", "field_value": "...", "confidence": 0.9, '
        f'"source_evidence": "quote from reply"}}]'
    )

    result = call_llm(system_prompt, user_prompt)
    return _parse_extraction_result(result)


def _build_combined_text(documents: list[dict]) -> str:
    """Build combined text from multiple documents with source labels."""
    parts = []
    for doc in documents:
        source_type = doc.get("source_type", "document")
        filename = doc.get("filename", "unknown")
        raw_text = doc.get("raw_text", "")
        if raw_text.strip():
            parts.append(f"[Source: {source_type} — {filename}]\n{raw_text[:4000]}")
    return "\n\n---\n\n".join(parts)


def _parse_extraction_result(result: str | None) -> list[dict]:
    """Parse LLM extraction result into structured fields."""
    if not result:
        return []

    try:
        json_match = re.search(r'\[.*\]', result, re.DOTALL)
        if json_match:
            fields = json.loads(json_match.group())
            for f in fields:
                f["field_id"] = str(uuid.uuid4())[:8]
                f["status"] = "extracted"
                f.setdefault("confidence", 0.7)
                f.setdefault("source_evidence", "")
            return fields
    except (json.JSONDecodeError, Exception) as e:
        logger.warning("Failed to parse extraction result: %s", e)

    return []
