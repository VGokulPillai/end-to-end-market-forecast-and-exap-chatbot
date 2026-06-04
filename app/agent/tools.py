"""LangGraph tool definitions wrapping existing EXAP services."""
from __future__ import annotations

import json
import logging
from typing import Any, Optional

from langchain_core.tools import tool

logger = logging.getLogger(__name__)


@tool
def extract_door_parameters(text: str, existing_baseline_json: str = "null", existing_proposed_json: str = "null") -> str:
    """Extract door parameters (baseline and proposed) from user text.

    Use this when the user describes a door configuration or modification.
    Returns JSON with baseline, proposed, missing_params, and follow_ups.
    """
    from app.services.extraction_service import extract_parameters
    from app.models.schemas import DoorBaseline, DoorProposed

    existing_baseline = None
    existing_proposed = None

    try:
        b_data = json.loads(existing_baseline_json)
        if b_data:
            existing_baseline = DoorBaseline(**b_data)
    except Exception:
        pass

    try:
        p_data = json.loads(existing_proposed_json)
        if p_data:
            existing_proposed = DoorProposed(**p_data)
    except Exception:
        pass

    baseline, proposed, missing, follow_ups = extract_parameters(
        text, existing_baseline=existing_baseline, existing_proposed=existing_proposed,
    )

    result = {
        "baseline": baseline.model_dump() if baseline else None,
        "proposed": proposed.model_dump() if proposed else None,
        "missing_params": missing,
        "follow_ups": [fq.model_dump() for fq in follow_ups],
    }
    return json.dumps(result)


@tool
def compare_dimensions(baseline_json: str, proposed_json: str) -> str:
    """Run deterministic numerical comparison between baseline and proposed door parameters.

    Use this after both baseline and proposed parameters are fully extracted.
    Returns comparison deltas with tolerance checks.
    """
    from app.models.schemas import DoorBaseline, DoorProposed
    from app.services.comparison_service import compare_parameters

    try:
        baseline = DoorBaseline(**json.loads(baseline_json))
        proposed = DoorProposed(**json.loads(proposed_json))
        comparison = compare_parameters(baseline, proposed)
        return json.dumps(comparison.model_dump())
    except Exception as e:
        logger.error("Comparison failed: %s", e)
        return json.dumps({"error": str(e), "deltas": []})


@tool
def evaluate_rules(baseline_json: str, proposed_json: str, comparison_json: str) -> str:
    """Evaluate EXAP rules against the comparison results.

    Returns per-parameter verdicts and overall verdict.
    """
    from app.models.schemas import DoorBaseline, DoorProposed, NumericalComparison
    from app.services.rule_retrieval_service import retrieve_rules_for_assessment
    from app.services.rule_engine import evaluate_rules as eval_rules, determine_overall_verdict

    try:
        baseline = DoorBaseline(**json.loads(baseline_json))
        proposed = DoorProposed(**json.loads(proposed_json))
        comparison = NumericalComparison(**json.loads(comparison_json))

        rules = retrieve_rules_for_assessment(baseline, proposed)
        verdicts = eval_rules(baseline, proposed, comparison, rules)
        overall = determine_overall_verdict(verdicts)

        return json.dumps({
            "verdicts": [v.model_dump() for v in verdicts],
            "overall_verdict": overall.value if overall else None,
        })
    except Exception as e:
        logger.error("Rule evaluation failed: %s", e)
        return json.dumps({"error": str(e), "verdicts": [], "overall_verdict": None})


@tool
def search_evidence(query: str, manufacturer: str = "", product: str = "") -> str:
    """Search for test evidence across UC tables, vector search, and web.

    Use when assessment requires supporting evidence or user asks for evidence.
    """
    from app.services.evidence_search_service import search_evidence as do_search

    try:
        results = do_search(query=query, manufacturer=manufacturer, product=product)
        return json.dumps([e.model_dump() for e in results[:5]])
    except Exception as e:
        logger.error("Evidence search failed: %s", e)
        return json.dumps([])


@tool
def generate_report(session_id: str) -> str:
    """Generate a formal EXAP assessment report with PDF.

    Use when user requests a report after assessment is complete.
    """
    from app.services.report_service import generate_report as do_report

    try:
        report = do_report(session_id)
        if report:
            return json.dumps({"report_id": report.report_id, "title": report.title, "success": True})
        return json.dumps({"success": False, "error": "Report generation failed"})
    except Exception as e:
        logger.error("Report generation failed: %s", e)
        return json.dumps({"success": False, "error": str(e)})


@tool
def answer_exap_question(question: str) -> str:
    """Answer a general question about EXAP rules, fire doors, or testing standards.

    Use for Q&A that doesn't require a full assessment.
    """
    from app.services.llm_service import call_llm

    system_prompt = (
        "You are an expert EXAP (Extended Application) fire door assessment specialist. "
        "Answer questions about EXAP rules, fire door regulations, testing standards, and fire safety. "
        "Be precise and reference specific standards (EN 15269, BS 476-22, etc.) where possible. "
        "If unsure, say so. Keep answers concise and professional."
    )
    response = call_llm(system_prompt, question)
    return response or "I don't have enough information to answer that question."


ALL_TOOLS = [
    extract_door_parameters,
    compare_dimensions,
    evaluate_rules,
    search_evidence,
    generate_report,
    answer_exap_question,
]
