"""Unit tests for comparison_service."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.models.schemas import DoorBaseline, DoorProposed, IntumescentSeal, GlazingSpec, FrameSpec
from app.services.comparison_service import compare_parameters


class TestCompareParameters:
    def test_height_increase(self):
        baseline = DoorBaseline(height_mm=2040, width_mm=926, thickness_mm=44)
        proposed = DoorProposed(height_mm=2100, width_mm=926, thickness_mm=44)
        result = compare_parameters(baseline, proposed)

        height_delta = next(d for d in result.deltas if d.parameter == "height")
        assert height_delta.delta == 60.0
        assert height_delta.within_tolerance is True  # 60 <= 100mm tolerance

    def test_width_exceeds_tolerance(self):
        baseline = DoorBaseline(height_mm=2040, width_mm=926, thickness_mm=44)
        proposed = DoorProposed(height_mm=2040, width_mm=1000, thickness_mm=44)
        result = compare_parameters(baseline, proposed)

        width_delta = next(d for d in result.deltas if d.parameter == "width")
        assert width_delta.delta == 74.0
        assert width_delta.within_tolerance is False  # 74 > 50mm tolerance

    def test_thickness_reduction(self):
        baseline = DoorBaseline(height_mm=2040, width_mm=926, thickness_mm=44)
        proposed = DoorProposed(height_mm=2040, width_mm=926, thickness_mm=40)
        result = compare_parameters(baseline, proposed)

        thick_delta = next(d for d in result.deltas if d.parameter == "thickness")
        assert thick_delta.delta == -4.0
        assert thick_delta.within_tolerance is False  # 0mm tolerance means no reduction

    def test_area_calculation(self):
        baseline = DoorBaseline(height_mm=2040, width_mm=926, thickness_mm=44)
        proposed = DoorProposed(height_mm=2100, width_mm=950, thickness_mm=44)
        result = compare_parameters(baseline, proposed)

        assert result.area_baseline_m2 is not None
        assert result.area_proposed_m2 is not None
        assert abs(result.area_baseline_m2 - 1.889) < 0.001
        assert abs(result.area_proposed_m2 - 1.995) < 0.001
        assert result.area_delta_percent is not None
        assert result.area_delta_percent > 0

    def test_no_changes(self):
        baseline = DoorBaseline(height_mm=2040, width_mm=926, thickness_mm=44)
        proposed = DoorProposed(height_mm=2040, width_mm=926, thickness_mm=44)
        result = compare_parameters(baseline, proposed)

        for d in result.deltas:
            if d.delta is not None:
                assert d.delta == 0.0

    def test_seal_dimensions(self):
        baseline = DoorBaseline(
            height_mm=2040, width_mm=926, thickness_mm=44,
            intumescent_seal=IntumescentSeal(width_mm=15, depth_mm=4),
        )
        proposed = DoorProposed(
            height_mm=2040, width_mm=926, thickness_mm=44,
            intumescent_seal=IntumescentSeal(width_mm=20, depth_mm=4),
        )
        result = compare_parameters(baseline, proposed)

        seal_delta = next((d for d in result.deltas if d.parameter == "seal_width"), None)
        assert seal_delta is not None
        assert seal_delta.delta == 5.0

    def test_glazing_area_percentage(self):
        baseline = DoorBaseline(
            height_mm=2040, width_mm=926, thickness_mm=44,
            glazing=GlazingSpec(max_area_m2=0.3),
        )
        proposed = DoorProposed(
            height_mm=2040, width_mm=926, thickness_mm=44,
            glazing=GlazingSpec(max_area_m2=0.4),
        )
        result = compare_parameters(baseline, proposed)
        assert result.glazing_percent_of_leaf is not None
        # 0.4 / (2040*926/1000000) = 0.4 / 1.889 ≈ 21.17%
        assert result.glazing_percent_of_leaf < 25.0
