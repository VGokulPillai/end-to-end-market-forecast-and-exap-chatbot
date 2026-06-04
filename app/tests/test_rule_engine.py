"""Unit tests for rule_engine."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.models.schemas import (
    DimensionDelta,
    DoorBaseline,
    DoorProposed,
    IntumescentSeal,
    NumericalComparison,
    Rule,
    Verdict,
)
from app.services.rule_engine import determine_overall_verdict, evaluate_rules


def _make_comparison(height_delta=0, width_delta=0, thickness_delta=0):
    """Helper to build a comparison with basic deltas."""
    deltas = []
    if height_delta is not None:
        deltas.append(DimensionDelta(
            parameter="height_mm", baseline_value=2040, proposed_value=2040 + height_delta,
            delta=height_delta, delta_percent=(height_delta / 2040) * 100, unit="mm",
            within_tolerance=abs(height_delta) <= 100, tolerance_limit=100,
        ))
    if width_delta is not None:
        deltas.append(DimensionDelta(
            parameter="width_mm", baseline_value=926, proposed_value=926 + width_delta,
            delta=width_delta, delta_percent=(width_delta / 926) * 100, unit="mm",
            within_tolerance=abs(width_delta) <= 50, tolerance_limit=50,
        ))
    if thickness_delta is not None:
        deltas.append(DimensionDelta(
            parameter="thickness_mm", baseline_value=44, proposed_value=44 + thickness_delta,
            delta=thickness_delta, delta_percent=(thickness_delta / 44) * 100, unit="mm",
            within_tolerance=thickness_delta >= 0, tolerance_limit=0,
        ))
    return NumericalComparison(deltas=deltas)


class TestEvaluateRules:
    def test_height_within_tolerance(self):
        baseline = DoorBaseline(height_mm=2040, width_mm=926, thickness_mm=44, fire_rating_minutes=30)
        proposed = DoorProposed(height_mm=2100, width_mm=926, thickness_mm=44)
        comparison = _make_comparison(height_delta=60)

        rules = [Rule(
            rule_id="EXAP_HEIGHT_001", clause_ref="Clause 4.2.1",
            category="height", parameter="height_mm",
            description="Max height increase 100mm",
            logic_type="max_increase",
            threshold_json={"max_increase_mm": 100, "fire_ratings": [30, 60]},
        )]

        verdicts = evaluate_rules(baseline, proposed, comparison, rules)
        assert len(verdicts) == 1
        assert verdicts[0].verdict == Verdict.POSSIBLE

    def test_height_exceeds_tolerance(self):
        baseline = DoorBaseline(height_mm=2040, width_mm=926, thickness_mm=44, fire_rating_minutes=30)
        proposed = DoorProposed(height_mm=2200, width_mm=926, thickness_mm=44)
        comparison = _make_comparison(height_delta=160)

        rules = [Rule(
            rule_id="EXAP_HEIGHT_001", clause_ref="Clause 4.2.1",
            category="height", parameter="height_mm",
            description="Max height increase 100mm",
            logic_type="max_increase",
            threshold_json={"max_increase_mm": 100, "fire_ratings": [30, 60]},
        )]

        verdicts = evaluate_rules(baseline, proposed, comparison, rules)
        assert len(verdicts) == 1
        assert verdicts[0].verdict == Verdict.NOT_POSSIBLE

    def test_height_conditional(self):
        baseline = DoorBaseline(height_mm=2040, width_mm=926, thickness_mm=44, fire_rating_minutes=30)
        proposed = DoorProposed(height_mm=2160, width_mm=926, thickness_mm=44)
        comparison = _make_comparison(height_delta=120)

        rules = [Rule(
            rule_id="EXAP_HEIGHT_001", clause_ref="Clause 4.2.1",
            category="height", parameter="height_mm",
            description="Max height increase 100mm",
            logic_type="max_increase",
            threshold_json={"max_increase_mm": 100, "fire_ratings": [30, 60]},
        )]

        verdicts = evaluate_rules(baseline, proposed, comparison, rules)
        assert verdicts[0].verdict == Verdict.CONDITIONAL

    def test_thickness_reduction_not_possible(self):
        baseline = DoorBaseline(height_mm=2040, width_mm=926, thickness_mm=44, fire_rating_minutes=30)
        proposed = DoorProposed(height_mm=2040, width_mm=926, thickness_mm=40)
        comparison = _make_comparison(thickness_delta=-4)

        rules = [Rule(
            rule_id="EXAP_THICKNESS_001", clause_ref="Clause 4.2.3",
            category="thickness", parameter="thickness_mm",
            description="No reduction allowed",
            logic_type="no_reduction",
            threshold_json={"min_delta_mm": 0},
        )]

        verdicts = evaluate_rules(baseline, proposed, comparison, rules)
        assert verdicts[0].verdict == Verdict.NOT_POSSIBLE

    def test_seal_meets_minimum(self):
        baseline = DoorBaseline(
            height_mm=2040, width_mm=926, thickness_mm=44, fire_rating_minutes=30,
            intumescent_seal=IntumescentSeal(width_mm=15, depth_mm=4),
        )
        proposed = DoorProposed(
            height_mm=2040, width_mm=926, thickness_mm=44,
            intumescent_seal=IntumescentSeal(width_mm=15, depth_mm=4),
        )
        comparison = _make_comparison()

        rules = [Rule(
            rule_id="EXAP_SEAL_001", clause_ref="Clause 4.4.1",
            category="intumescent_seal", parameter="intumescent_seal",
            description="Min seal 10x4 for FD30",
            logic_type="min_dimensions",
            threshold_json={"FD30_min_width_mm": 10, "FD30_min_depth_mm": 4, "FD60_min_width_mm": 15, "FD60_min_depth_mm": 4},
        )]

        verdicts = evaluate_rules(baseline, proposed, comparison, rules)
        assert verdicts[0].verdict == Verdict.POSSIBLE

    def test_seal_below_minimum(self):
        baseline = DoorBaseline(
            height_mm=2040, width_mm=926, thickness_mm=44, fire_rating_minutes=60,
            intumescent_seal=IntumescentSeal(width_mm=10, depth_mm=3),
        )
        proposed = DoorProposed(
            height_mm=2040, width_mm=926, thickness_mm=44,
            intumescent_seal=IntumescentSeal(width_mm=10, depth_mm=3),
        )
        comparison = _make_comparison()

        rules = [Rule(
            rule_id="EXAP_SEAL_001", clause_ref="Clause 4.4.1",
            category="intumescent_seal", parameter="intumescent_seal",
            description="Min seal 15x4 for FD60",
            logic_type="min_dimensions",
            threshold_json={"FD30_min_width_mm": 10, "FD30_min_depth_mm": 4, "FD60_min_width_mm": 15, "FD60_min_depth_mm": 4},
        )]

        verdicts = evaluate_rules(baseline, proposed, comparison, rules)
        assert verdicts[0].verdict == Verdict.NOT_POSSIBLE


class TestOverallVerdict:
    def test_all_possible(self):
        from app.models.schemas import ParameterVerdict
        verdicts = [
            ParameterVerdict(parameter="height", verdict=Verdict.POSSIBLE, explanation="ok"),
            ParameterVerdict(parameter="width", verdict=Verdict.POSSIBLE, explanation="ok"),
        ]
        assert determine_overall_verdict(verdicts) == Verdict.POSSIBLE

    def test_one_not_possible(self):
        from app.models.schemas import ParameterVerdict
        verdicts = [
            ParameterVerdict(parameter="height", verdict=Verdict.POSSIBLE, explanation="ok"),
            ParameterVerdict(parameter="width", verdict=Verdict.NOT_POSSIBLE, explanation="exceeds"),
        ]
        assert determine_overall_verdict(verdicts) == Verdict.NOT_POSSIBLE

    def test_conditional_is_mid_priority(self):
        from app.models.schemas import ParameterVerdict
        verdicts = [
            ParameterVerdict(parameter="height", verdict=Verdict.POSSIBLE, explanation="ok"),
            ParameterVerdict(parameter="hardware", verdict=Verdict.CONDITIONAL, explanation="needs evidence"),
        ]
        assert determine_overall_verdict(verdicts) == Verdict.CONDITIONAL

    def test_empty_verdicts(self):
        assert determine_overall_verdict([]) == Verdict.INSUFFICIENT_EVIDENCE
