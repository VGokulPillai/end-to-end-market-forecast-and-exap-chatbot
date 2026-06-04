"""Intent classification service."""
from __future__ import annotations

import logging
import re
from typing import Optional

from app.models.schemas import Intent
from app.prompts.intent_prompt import INTENT_SYSTEM_PROMPT, INTENT_USER_TEMPLATE
from app.services.llm_service import call_llm_json

logger = logging.getLogger(__name__)

# Keyword patterns for fast classification fallback (all applied case-insensitively)
_ASSESSMENT_KEYWORDS = [
    r"\b(assess|assessment|evaluate|check\s+if|can\s+i|is\s+it\s+possible)\b",
    r"\b(increase|decrease|reduce|modify|change|replace)\b.*\b(height|width|thick|door|leaf)\b",
    r"\b\d+\s*mm\b.*\b(to|from|increase|height|width)\b",
    r"\bfd\s*\d+\b",
    r"\b(halspan|premdor|jeld.?wen|moralt|vicaima|door.?stop)\b",
    r"\b(fire\s*door|door\s*leaf|single\s*leaf|double\s*leaf|timber\s*door)\b",
    r"\b(tested|baseline|certified|original)\b.*\b(door|size|config|dim)\b",
    r"\b(i\s+have|we\s+have|our)\b.*\b(door|fd\d+)\b",
    r"\b\d+\s*mm\s*[x×]\s*\d+\s*mm\b",
    r"\b(intumescent|seal)\b",
]

_EVIDENCE_KEYWORDS = [
    r"\b(evidence|test\s+report|certification|certificate|dop|exap\s+report)\b",
    r"\b(find|search|look\s+for)\b.*\b(document|report|evidence)\b",
]

_PRODUCT_KEYWORDS = [
    r"\b(product|manufacturer|door\s+set|range)\b.*\b(info|detail|spec|data)\b",
]

_REPORT_KEYWORDS = [
    r"\b(generate|create|download|export)\b.*\b(report|pdf|summary)\b",
]


def classify_intent(
    message: str,
    has_pending_followups: bool = False,
) -> Intent:
    """Classify user message intent.

    Uses keyword matching first for speed, falls back to LLM for ambiguous cases.
    """
    # If there are pending follow-ups and message is short/answer-like, it's a follow-up
    if has_pending_followups and _looks_like_answer(message):
        return Intent.FOLLOW_UP_RESPONSE

    # Fast keyword classification
    keyword_intent = _keyword_classify(message)
    if keyword_intent:
        return keyword_intent

    # LLM classification for ambiguous cases
    return _llm_classify(message, has_pending_followups)


def _looks_like_answer(message: str) -> bool:
    """Check if message looks like an answer to a follow-up question."""
    msg = message.strip().lower()
    # Short responses, numeric answers, or option selections
    if len(msg.split()) <= 8:
        return True
    if re.match(r"^\d+", msg):
        return True
    if msg in ("yes", "no", "single", "double", "fd30", "fd60", "fd90", "fd120"):
        return True
    # Contains dimension-like data (answering with specs)
    if re.search(r"\d+\s*mm", msg):
        return True
    # Contains manufacturer names or product references
    if re.search(r"\b(halspan|premdor|jeld.?wen|moralt|fd\d+)\b", msg):
        return True
    return False


def _keyword_classify(message: str) -> Optional[Intent]:
    """Classify using keyword patterns (case-insensitive)."""
    for pattern in _REPORT_KEYWORDS:
        if re.search(pattern, message, re.IGNORECASE):
            return Intent.REPORT_GENERATION

    for pattern in _ASSESSMENT_KEYWORDS:
        if re.search(pattern, message, re.IGNORECASE):
            return Intent.FULL_ASSESSMENT

    for pattern in _EVIDENCE_KEYWORDS:
        if re.search(pattern, message, re.IGNORECASE):
            return Intent.EVIDENCE_SEARCH

    for pattern in _PRODUCT_KEYWORDS:
        if re.search(pattern, message, re.IGNORECASE):
            return Intent.PRODUCT_LOOKUP

    return None


def _llm_classify(message: str, has_pending_followups: bool) -> Intent:
    """Use LLM for intent classification."""
    pending = "Yes, follow-up questions are pending" if has_pending_followups else "None"
    user_prompt = INTENT_USER_TEMPLATE.format(
        message=message,
        pending_followups=pending,
    )

    result = call_llm_json(INTENT_SYSTEM_PROMPT, user_prompt, temperature=0.0)

    intent_str = result.get("intent", "SIMPLE_QA")
    try:
        return Intent(intent_str)
    except ValueError:
        return Intent.SIMPLE_QA
