"""Deterministic numerical comparison service for door parameters."""
from __future__ import annotations

from typing import Optional

from app.models.schemas import (
    DimensionDelta,
    DoorBaseline,
    DoorProposed,
    NumericalComparison,
)


def _compute_delta(
    parameter: str,
    baseline_val: Optional[float],
    proposed_val: Optional[float],
    unit: str = "mm",
    tolerance_limit: Optional[float] = None,
) -> Optional[DimensionDelta]:
    """Compute delta for a single parameter pair.

    Returns None if both values are missing or if we cannot compute a meaningful delta.
    """
    if baseline_val is None or proposed_val is None:
        return None

    delta = round(proposed_val - baseline_val, 2)
    delta_percent = None
    within_tolerance = None

    if baseline_val != 0:
        delta_percent = round((delta / baseline_val) * 100, 2)
    if tolerance_limit is not None:
        within_tolerance = abs(delta) <= tolerance_limit

    return DimensionDelta(
        parameter=parameter,
        baseline_value=baseline_val,
        proposed_value=proposed_val,
        delta=delta,
        delta_percent=delta_percent,
        unit=unit,
        within_tolerance=within_tolerance,
        tolerance_limit=tolerance_limit,
    )


def _compute_area(height_mm: Optional[float], width_mm: Optional[float]) -> Optional[float]:
    """Compute area in m² from height and width in mm."""
    if height_mm is not None and width_mm is not None:
        return round((height_mm * width_mm) / 1_000_000, 4)
    return None


def compare_parameters(
    baseline: DoorBaseline,
    proposed: DoorProposed,
) -> NumericalComparison:
    """Run deterministic comparison of all measurable parameters."""
    deltas: list[DimensionDelta] = []

    # Height comparison - EXAP typically allows max +100mm increase
    d = _compute_delta("height", baseline.height_mm, proposed.height_mm, "mm", tolerance_limit=100.0)
    if d:
        deltas.append(d)

    # Width comparison - EXAP typically restricts increases
    d = _compute_delta("width", baseline.width_mm, proposed.width_mm, "mm", tolerance_limit=50.0)
    if d:
        deltas.append(d)

    # Thickness comparison - must not reduce
    d = _compute_delta("thickness", baseline.thickness_mm, proposed.thickness_mm, "mm", tolerance_limit=0.0)
    if d:
        deltas.append(d)

    # Frame depth
    base_frame_depth = baseline.frame.depth_mm if baseline.frame else None
    prop_frame_depth = proposed.frame.depth_mm if proposed.frame else None
    d = _compute_delta("frame_depth", base_frame_depth, prop_frame_depth, "mm")
    if d:
        deltas.append(d)

    # Seal dimensions
    base_seal_w = baseline.intumescent_seal.width_mm if baseline.intumescent_seal else None
    prop_seal_w = proposed.intumescent_seal.width_mm if proposed.intumescent_seal else None
    d = _compute_delta("seal_width", base_seal_w, prop_seal_w, "mm")
    if d:
        deltas.append(d)

    base_seal_d = baseline.intumescent_seal.depth_mm if baseline.intumescent_seal else None
    prop_seal_d = proposed.intumescent_seal.depth_mm if proposed.intumescent_seal else None
    d = _compute_delta("seal_depth", base_seal_d, prop_seal_d, "mm")
    if d:
        deltas.append(d)

    # Area computations
    area_baseline = _compute_area(baseline.height_mm, baseline.width_mm)
    area_proposed = _compute_area(proposed.height_mm, proposed.width_mm)
    area_delta = None
    area_delta_percent = None
    if area_baseline is not None and area_proposed is not None:
        area_delta = round(area_proposed - area_baseline, 4)
        if area_baseline != 0:
            area_delta_percent = round((area_delta / area_baseline) * 100, 2)

    # Glazing area
    glaz_base = baseline.glazing.max_area_m2 if baseline.glazing else None
    glaz_prop = proposed.glazing.max_area_m2 if proposed.glazing else None
    glazing_percent = None
    if glaz_prop is not None and area_proposed is not None and area_proposed > 0:
        glazing_percent = round((glaz_prop / area_proposed) * 100, 2)

    return NumericalComparison(
        deltas=deltas,
        area_baseline_m2=area_baseline,
        area_proposed_m2=area_proposed,
        area_delta_m2=area_delta,
        area_delta_percent=area_delta_percent,
        glazing_area_baseline_m2=glaz_base,
        glazing_area_proposed_m2=glaz_prop,
        glazing_percent_of_leaf=glazing_percent,
    )
