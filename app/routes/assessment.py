"""Assessment endpoints - extract, compare, evaluate (granular API)."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    CompareRequest,
    CompareResponse,
    EvaluateRequest,
    EvaluateResponse,
    ExtractRequest,
    ExtractResponse,
)
from app.services.comparison_service import compare_parameters
from app.services.extraction_service import extract_parameters
from app.services.rule_engine import determine_overall_verdict, evaluate_rules
from app.services.rule_retrieval_service import retrieve_rules_for_assessment
from app.services.session_service import (
    get_or_create_session,
    update_session_comparison,
    update_session_parameters,
    update_session_verdicts,
)

router = APIRouter(prefix="/api", tags=["assessment"])


@router.post("/extract", response_model=ExtractResponse)
async def extract_params(request: ExtractRequest):
    """Extract door parameters from natural language text."""
    session = get_or_create_session(request.session_id)

    baseline, proposed, missing, follow_ups = extract_parameters(
        request.text,
        existing_baseline=session.baseline,
        existing_proposed=session.proposed,
    )

    update_session_parameters(session.session_id, baseline, proposed, missing, follow_ups)

    return ExtractResponse(
        session_id=session.session_id,
        baseline=baseline,
        proposed=proposed,
        missing_parameters=missing,
        follow_ups=follow_ups,
    )


@router.post("/compare", response_model=CompareResponse)
async def compare_dims(request: CompareRequest):
    """Run numerical comparison on extracted parameters."""
    session = get_or_create_session(request.session_id)

    if not session.baseline or not session.proposed:
        raise HTTPException(
            status_code=400,
            detail="Both baseline and proposed parameters must be extracted before comparison.",
        )

    comparison = compare_parameters(session.baseline, session.proposed)
    update_session_comparison(session.session_id, comparison)

    return CompareResponse(
        session_id=session.session_id,
        comparison=comparison,
    )


@router.post("/evaluate", response_model=EvaluateResponse)
async def evaluate(request: EvaluateRequest):
    """Evaluate rules against the comparison results."""
    session = get_or_create_session(request.session_id)

    if not session.baseline or not session.proposed:
        raise HTTPException(
            status_code=400,
            detail="Parameters must be extracted before evaluation.",
        )
    if not session.comparison:
        raise HTTPException(
            status_code=400,
            detail="Numerical comparison must be run before evaluation.",
        )

    rules = retrieve_rules_for_assessment(session.baseline, session.proposed)
    verdicts = evaluate_rules(session.baseline, session.proposed, session.comparison, rules)
    overall = determine_overall_verdict(verdicts)

    update_session_verdicts(session.session_id, verdicts, overall)

    evidence_gaps = [
        v.parameter for v in verdicts if v.evidence_required
    ]

    return EvaluateResponse(
        session_id=session.session_id,
        verdicts=verdicts,
        overall_verdict=overall,
        evidence_gaps=evidence_gaps,
    )
