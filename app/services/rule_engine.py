"""Deterministic rule evaluation engine.

This module applies rules against extracted parameters using ONLY deterministic logic.
LLM is used only for generating human-readable explanations after the fact.
"""
from __future__ import annotations

import logging
from typing import Optional

from app.config import (
    VERDICT_CONDITIONAL,
    VERDICT_INSUFFICIENT_EVIDENCE,
    VERDICT_NEEDS_LAB,
    VERDICT_NOT_POSSIBLE,
    VERDICT_POSSIBLE,
)
from app.models.schemas import (
    DimensionDelta,
    DoorBaseline,
    DoorProposed,
    NumericalComparison,
    ParameterVerdict,
    Rule,
    Verdict,
)

logger = logging.getLogger(__name__)


def evaluate_rules(
    baseline: DoorBaseline,
    proposed: DoorProposed,
    comparison: NumericalComparison,
    rules: list[Rule],
) -> list[ParameterVerdict]:
    """Evaluate all applicable rules deterministically.

    Each rule is evaluated against the numerical comparison data.
    Returns a list of per-parameter verdicts.
    """
    verdicts: list[ParameterVerdict] = []

    for rule in rules:
        verdict = _evaluate_single_rule(rule, baseline, proposed, comparison)
        if verdict:
            verdicts.append(verdict)

    return verdicts


def _evaluate_single_rule(
    rule: Rule,
    baseline: DoorBaseline,
    proposed: DoorProposed,
    comparison: NumericalComparison,
) -> Optional[ParameterVerdict]:
    """Evaluate a single rule and return a verdict."""
    logic = rule.logic_type
    thresholds = rule.threshold_json or {}

    if logic == "max_increase":
        return _eval_max_increase(rule, baseline, proposed, comparison, thresholds)
    elif logic == "max_absolute":
        return _eval_max_absolute(rule, baseline, proposed, comparison, thresholds)
    elif logic == "no_reduction":
        return _eval_no_reduction(rule, baseline, proposed, comparison, thresholds)
    elif logic == "max_percentage":
        return _eval_max_percentage(rule, baseline, proposed, comparison, thresholds)
    elif logic == "min_dimensions":
        return _eval_min_dimensions(rule, baseline, proposed, comparison, thresholds)
    elif logic == "equivalence_check":
        return _eval_equivalence(rule, baseline, proposed, comparison, thresholds)
    elif logic == "configuration_check":
        return _eval_configuration(rule, baseline, proposed, comparison, thresholds)
    elif logic == "derived_from_dimensions":
        return _eval_area_derived(rule, baseline, proposed, comparison, thresholds)
    else:
        if rule.requires_evidence:
            return ParameterVerdict(
                parameter=rule.parameter,
                verdict=Verdict.INSUFFICIENT_EVIDENCE,
                rule_refs=[rule.rule_id],
                explanation=f"Rule {rule.clause_ref}: {rule.description} - requires specific assessment.",
                evidence_required=True,
            )
        return None


def _find_delta(comparison: NumericalComparison, parameter: str) -> Optional[DimensionDelta]:
    """Find a delta by parameter name."""
    for d in comparison.deltas:
        if d.parameter == parameter:
            return d
    return None


def _eval_max_increase(
    rule: Rule, baseline: DoorBaseline, proposed: DoorProposed,
    comparison: NumericalComparison, thresholds: dict,
) -> Optional[ParameterVerdict]:
    """Evaluate maximum increase threshold rules."""
    delta = _find_delta(comparison, rule.parameter)
    if not delta or delta.delta is None:
        return None

    max_increase = thresholds.get("max_increase_mm")
    if max_increase is None:
        return None

    # Check fire rating applicability
    applicable_ratings = thresholds.get("fire_ratings")
    if applicable_ratings and baseline.fire_rating_minutes:
        if baseline.fire_rating_minutes not in applicable_ratings:
            return None

    if delta.delta <= max_increase:
        verdict = Verdict.POSSIBLE
        explanation = (
            f"Proposed increase of {delta.delta}mm is within the maximum "
            f"allowable increase of {max_increase}mm per {rule.clause_ref}."
        )
    elif delta.delta <= max_increase * 1.5:
        verdict = Verdict.CONDITIONAL
        explanation = (
            f"Proposed increase of {delta.delta}mm exceeds the standard maximum "
            f"of {max_increase}mm per {rule.clause_ref}. May be possible with additional test evidence."
        )
    else:
        verdict = Verdict.NOT_POSSIBLE
        explanation = (
            f"Proposed increase of {delta.delta}mm significantly exceeds the maximum "
            f"allowable increase of {max_increase}mm per {rule.clause_ref}."
        )

    return ParameterVerdict(
        parameter=rule.parameter,
        verdict=verdict,
        rule_refs=[rule.rule_id],
        explanation=explanation,
        delta=delta,
        conditions=[f"Maximum increase: {max_increase}mm"] if verdict == Verdict.CONDITIONAL else [],
        evidence_required=verdict == Verdict.CONDITIONAL,
    )


def _eval_max_absolute(
    rule: Rule, baseline: DoorBaseline, proposed: DoorProposed,
    comparison: NumericalComparison, thresholds: dict,
) -> Optional[ParameterVerdict]:
    """Evaluate maximum absolute value rules."""
    delta = _find_delta(comparison, rule.parameter)
    if not delta or delta.proposed_value is None:
        return None

    # Determine applicable max based on fire rating
    max_val = None
    if baseline.fire_rating_minutes:
        key = f"FD{baseline.fire_rating_minutes}_max_mm"
        max_val = thresholds.get(key)
    if max_val is None:
        max_val = thresholds.get("max_mm")
    if max_val is None:
        return None

    if delta.proposed_value <= max_val:
        return ParameterVerdict(
            parameter=rule.parameter,
            verdict=Verdict.POSSIBLE,
            rule_refs=[rule.rule_id],
            explanation=f"Proposed {rule.parameter} of {delta.proposed_value}mm is within maximum of {max_val}mm per {rule.clause_ref}.",
            delta=delta,
        )
    else:
        return ParameterVerdict(
            parameter=rule.parameter,
            verdict=Verdict.NOT_POSSIBLE,
            rule_refs=[rule.rule_id],
            explanation=f"Proposed {rule.parameter} of {delta.proposed_value}mm exceeds maximum of {max_val}mm per {rule.clause_ref}.",
            delta=delta,
        )


def _eval_no_reduction(
    rule: Rule, baseline: DoorBaseline, proposed: DoorProposed,
    comparison: NumericalComparison, thresholds: dict,
) -> Optional[ParameterVerdict]:
    """Evaluate no-reduction rules (value must not decrease)."""
    delta = _find_delta(comparison, rule.parameter)
    if not delta or delta.delta is None:
        return None

    min_delta = thresholds.get("min_delta_mm", 0)

    if delta.delta >= min_delta:
        return ParameterVerdict(
            parameter=rule.parameter,
            verdict=Verdict.POSSIBLE,
            rule_refs=[rule.rule_id],
            explanation=f"{rule.parameter.title()} change of {delta.delta:+.1f}mm is acceptable per {rule.clause_ref} (no reduction from tested).",
            delta=delta,
        )
    else:
        return ParameterVerdict(
            parameter=rule.parameter,
            verdict=Verdict.NOT_POSSIBLE,
            rule_refs=[rule.rule_id],
            explanation=f"{rule.parameter.title()} reduction of {abs(delta.delta):.1f}mm is not permitted per {rule.clause_ref}. Thickness must not be reduced below tested value.",
            delta=delta,
        )


def _eval_max_percentage(
    rule: Rule, baseline: DoorBaseline, proposed: DoorProposed,
    comparison: NumericalComparison, thresholds: dict,
) -> Optional[ParameterVerdict]:
    """Evaluate maximum percentage rules (e.g., glazing area)."""
    max_pct = thresholds.get("max_percent_of_leaf")
    if max_pct is None:
        return None

    if comparison.glazing_percent_of_leaf is not None:
        if comparison.glazing_percent_of_leaf <= max_pct:
            return ParameterVerdict(
                parameter=rule.parameter,
                verdict=Verdict.POSSIBLE if not rule.requires_evidence else Verdict.CONDITIONAL,
                rule_refs=[rule.rule_id],
                explanation=f"Glazing area at {comparison.glazing_percent_of_leaf:.1f}% of leaf area is within {max_pct}% limit per {rule.clause_ref}.",
                conditions=["Fire-rated glass must be used"] if thresholds.get("requires_fire_rated_glass") else [],
                evidence_required=rule.requires_evidence,
            )
        else:
            return ParameterVerdict(
                parameter=rule.parameter,
                verdict=Verdict.NOT_POSSIBLE,
                rule_refs=[rule.rule_id],
                explanation=f"Glazing area at {comparison.glazing_percent_of_leaf:.1f}% exceeds maximum {max_pct}% of leaf area per {rule.clause_ref}.",
            )

    if proposed.glazing and rule.requires_evidence:
        return ParameterVerdict(
            parameter=rule.parameter,
            verdict=Verdict.INSUFFICIENT_EVIDENCE,
            rule_refs=[rule.rule_id],
            explanation=f"Glazing specification requires fire-rated glass certification evidence per {rule.clause_ref}.",
            evidence_required=True,
        )
    return None


def _eval_min_dimensions(
    rule: Rule, baseline: DoorBaseline, proposed: DoorProposed,
    comparison: NumericalComparison, thresholds: dict,
) -> Optional[ParameterVerdict]:
    """Evaluate minimum dimension rules (e.g., intumescent seal size)."""
    seal = proposed.intumescent_seal or (baseline.intumescent_seal if baseline else None)
    if not seal:
        return ParameterVerdict(
            parameter=rule.parameter,
            verdict=Verdict.INSUFFICIENT_EVIDENCE,
            rule_refs=[rule.rule_id],
            explanation=f"No intumescent seal specification provided. {rule.clause_ref} requires minimum seal dimensions.",
            evidence_required=True,
        )

    rating = baseline.fire_rating_minutes if baseline else None
    if not rating:
        rating = 30

    min_width_key = f"FD{rating}_min_width_mm"
    min_depth_key = f"FD{rating}_min_depth_mm"
    min_width = thresholds.get(min_width_key, thresholds.get("min_width_mm"))
    min_depth = thresholds.get(min_depth_key, thresholds.get("min_depth_mm"))

    issues = []
    if seal.width_mm is not None and min_width is not None:
        if seal.width_mm < min_width:
            issues.append(f"seal width {seal.width_mm}mm < minimum {min_width}mm")
    if seal.depth_mm is not None and min_depth is not None:
        if seal.depth_mm < min_depth:
            issues.append(f"seal depth {seal.depth_mm}mm < minimum {min_depth}mm")

    if issues:
        return ParameterVerdict(
            parameter=rule.parameter,
            verdict=Verdict.NOT_POSSIBLE,
            rule_refs=[rule.rule_id],
            explanation=f"Intumescent seal does not meet minimum requirements per {rule.clause_ref}: {'; '.join(issues)}.",
        )

    if seal.width_mm is not None or seal.depth_mm is not None:
        return ParameterVerdict(
            parameter=rule.parameter,
            verdict=Verdict.POSSIBLE,
            rule_refs=[rule.rule_id],
            explanation=f"Intumescent seal meets minimum dimension requirements per {rule.clause_ref}.",
        )

    return ParameterVerdict(
        parameter=rule.parameter,
        verdict=Verdict.INSUFFICIENT_EVIDENCE,
        rule_refs=[rule.rule_id],
        explanation=f"Seal dimensions not specified. Cannot verify compliance with {rule.clause_ref}.",
        evidence_required=True,
    )


def _eval_equivalence(
    rule: Rule, baseline: DoorBaseline, proposed: DoorProposed,
    comparison: NumericalComparison, thresholds: dict,
) -> Optional[ParameterVerdict]:
    """Evaluate equivalence rules (hardware, core material changes)."""
    return ParameterVerdict(
        parameter=rule.parameter,
        verdict=Verdict.CONDITIONAL,
        rule_refs=[rule.rule_id],
        explanation=f"{rule.description} Requires evidence of equivalent or better fire performance per {rule.clause_ref}.",
        evidence_required=True,
        conditions=["Equivalent or better fire performance must be demonstrated"],
    )


def _eval_configuration(
    rule: Rule, baseline: DoorBaseline, proposed: DoorProposed,
    comparison: NumericalComparison, thresholds: dict,
) -> Optional[ParameterVerdict]:
    """Evaluate configuration change rules (e.g., single -> double leaf)."""
    if baseline.leaf_count and proposed.leaf_count:
        if baseline.leaf_count != proposed.leaf_count:
            return ParameterVerdict(
                parameter=rule.parameter,
                verdict=Verdict.NEEDS_LAB_ASSESSMENT,
                rule_refs=[rule.rule_id],
                explanation=f"Leaf configuration change (from {baseline.leaf_count} to {proposed.leaf_count} leaf) requires specific test evidence or laboratory assessment per {rule.clause_ref}.",
                evidence_required=True,
            )
    return None


def _eval_area_derived(
    rule: Rule, baseline: DoorBaseline, proposed: DoorProposed,
    comparison: NumericalComparison, thresholds: dict,
) -> Optional[ParameterVerdict]:
    """Evaluate area rules derived from dimensional changes."""
    if comparison.area_delta_percent is not None:
        if comparison.area_delta_percent <= 5.0:
            return ParameterVerdict(
                parameter="area",
                verdict=Verdict.POSSIBLE,
                rule_refs=[rule.rule_id],
                explanation=f"Area increase of {comparison.area_delta_percent:.1f}% is within acceptable range per {rule.clause_ref}.",
            )
        elif comparison.area_delta_percent <= 10.0:
            return ParameterVerdict(
                parameter="area",
                verdict=Verdict.CONDITIONAL,
                rule_refs=[rule.rule_id],
                explanation=f"Area increase of {comparison.area_delta_percent:.1f}% is marginal. Individual dimensional checks determine compliance per {rule.clause_ref}.",
                conditions=["Individual height and width changes must each comply"],
            )
        else:
            return ParameterVerdict(
                parameter="area",
                verdict=Verdict.NOT_POSSIBLE,
                rule_refs=[rule.rule_id],
                explanation=f"Area increase of {comparison.area_delta_percent:.1f}% exceeds acceptable limits per {rule.clause_ref}.",
            )
    return None


def determine_overall_verdict(verdicts: list[ParameterVerdict]) -> Verdict:
    """Determine the overall assessment verdict from individual parameter verdicts.

    Logic: Most restrictive verdict wins.
    """
    if not verdicts:
        return Verdict.INSUFFICIENT_EVIDENCE

    priority = [
        Verdict.NOT_POSSIBLE,
        Verdict.NEEDS_LAB_ASSESSMENT,
        Verdict.CONDITIONAL,
        Verdict.INSUFFICIENT_EVIDENCE,
        Verdict.POSSIBLE,
    ]

    for v in priority:
        if any(pv.verdict == v for pv in verdicts):
            return v

    return Verdict.POSSIBLE
