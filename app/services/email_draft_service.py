"""Email Draft Service - Generate professional follow-up emails to customers.

Takes gap analysis results and generates clear, professional emails
requesting missing information for EXAP assessments.
"""
from __future__ import annotations

import logging
from typing import Any

from app.services.llm_service import call_llm

logger = logging.getLogger(__name__)


def draft_follow_up_email(
    gaps: list[dict],
    extracted_fields: list[dict],
    customer_name: str = "",
    project_reference: str = "",
) -> dict:
    """Generate a professional follow-up email requesting missing information.

    Args:
        gaps: List of gap dicts with field_name, reason, priority, follow_up_question
        extracted_fields: Already extracted fields (for context)
        customer_name: Customer name for personalization
        project_reference: Project reference for the email

    Returns:
        Dict with 'subject', 'body', 'gap_count', 'priority_breakdown'
    """
    if not gaps:
        return {
            "subject": "",
            "body": "All required information has been provided. No follow-up needed.",
            "gap_count": 0,
            "priority_breakdown": {},
        }

    open_gaps = [g for g in gaps if g.get("status") != "resolved"]
    if not open_gaps:
        return {
            "subject": "",
            "body": "All gaps have been resolved. Assessment can proceed.",
            "gap_count": 0,
            "priority_breakdown": {},
        }

    high_gaps = [g for g in open_gaps if g.get("priority") == "high"]
    medium_gaps = [g for g in open_gaps if g.get("priority") == "medium"]
    low_gaps = [g for g in open_gaps if g.get("priority") == "low"]

    extracted_summary = ", ".join(
        f"{f['field_name']}={f['field_value']}"
        for f in extracted_fields[:8]
        if f.get("field_value")
    )

    gaps_for_prompt = "\n".join(
        f"- [{g.get('priority','').upper()}] {g.get('follow_up_question', g.get('reason', ''))}"
        for g in open_gaps[:12]
    )

    system_prompt = (
        "You are a professional testing laboratory coordinator at Element Materials Technology. "
        "Draft a clear, courteous follow-up email to a customer requesting missing information "
        "needed to complete an EXAP fire door assessment. "
        "Be professional but not overly formal. Number the questions clearly."
    )

    customer_ref = customer_name or "Customer"
    project_ref = f" (Ref: {project_reference})" if project_reference else ""

    user_prompt = (
        f"Draft a follow-up email for this EXAP assessment.\n\n"
        f"Customer: {customer_ref}{project_ref}\n"
        f"Already extracted: {extracted_summary}\n\n"
        f"Missing information we need:\n{gaps_for_prompt}\n\n"
        f"Write a professional email with:\n"
        f"1. Brief greeting referencing their enquiry\n"
        f"2. Acknowledge what we already have\n"
        f"3. Numbered list of questions (most critical first)\n"
        f"4. Note that this information is needed to complete the EXAP assessment\n"
        f"5. Professional sign-off from 'Element Technical Team'\n\n"
        f"Return the email body only (no subject line separately)."
    )

    body = call_llm(system_prompt, user_prompt)

    if not body:
        body = _template_fallback(open_gaps, customer_ref, extracted_summary)

    subject = f"EXAP Assessment — Additional Information Required{project_ref}"

    return {
        "subject": subject,
        "body": body,
        "gap_count": len(open_gaps),
        "priority_breakdown": {
            "high": len(high_gaps),
            "medium": len(medium_gaps),
            "low": len(low_gaps),
        },
    }


def _template_fallback(gaps: list[dict], customer: str, extracted: str) -> str:
    """Fallback template if LLM is unavailable."""
    questions = "\n".join(
        f"{i+1}. {g.get('follow_up_question') or 'Please provide: ' + g.get('field_name', '').replace('_', ' ')}"
        for i, g in enumerate(gaps[:10])
    )

    return (
        f"Dear {customer},\n\n"
        f"Thank you for your EXAP fire door assessment enquiry.\n\n"
        f"We have reviewed the documentation provided and extracted the following: "
        f"{extracted}\n\n"
        f"To proceed with the full EXAP assessment, we require the following additional information:\n\n"
        f"{questions}\n\n"
        f"This information is essential for us to evaluate the proposed modification against "
        f"the applicable EXAP extended application rules (BS EN 15269 / EN 1634).\n\n"
        f"Please provide these details at your earliest convenience so we can proceed.\n\n"
        f"Kind regards,\n"
        f"Element Technical Team\n"
        f"Element Materials Technology"
    )
