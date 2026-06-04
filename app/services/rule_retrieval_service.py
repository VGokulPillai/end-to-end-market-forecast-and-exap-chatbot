"""Rule retrieval from Unity Catalog and Vector Search."""
from __future__ import annotations

import json
import logging
from typing import Optional

from app.config import ENABLE_VECTOR_SEARCH, TABLE_RULES
from app.models.schemas import DoorBaseline, DoorProposed, Rule
from app.prompts.rule_matching_prompt import (
    RULE_MATCHING_SYSTEM_PROMPT,
    RULE_MATCHING_USER_TEMPLATE,
)
from app.repositories.uc_repository import execute_sql, get_rules
from app.services.llm_service import call_llm_json

logger = logging.getLogger(__name__)

# Fallback in-memory rules for when UC is unavailable
_FALLBACK_RULES: list[Rule] = [
    Rule(
        rule_id="EXAP_HEIGHT_001",
        clause_ref="Clause 4.2.1",
        category="height",
        parameter="height_mm",
        description="Maximum height increase of 100mm above tested size for single-leaf timber doors (FD30/FD60).",
        logic_type="max_increase",
        threshold_json={"max_increase_mm": 100, "fire_ratings": [30, 60]},
        requires_evidence=False,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
    Rule(
        rule_id="EXAP_WIDTH_001",
        clause_ref="Clause 4.2.2",
        category="width",
        parameter="width_mm",
        description="Maximum width increase of 50mm above tested size for single-leaf timber doors.",
        logic_type="max_increase",
        threshold_json={"max_increase_mm": 50},
        requires_evidence=False,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
    Rule(
        rule_id="EXAP_WIDTH_002",
        clause_ref="Clause 4.2.2(b)",
        category="width",
        parameter="width_mm",
        description="Maximum single leaf width 1200mm (FD30) or 1100mm (FD60).",
        logic_type="max_absolute",
        threshold_json={"FD30_max_mm": 1200, "FD60_max_mm": 1100},
        requires_evidence=False,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
    Rule(
        rule_id="EXAP_THICKNESS_001",
        clause_ref="Clause 4.2.3",
        category="thickness",
        parameter="thickness_mm",
        description="Leaf thickness must not be reduced below the tested thickness. Increase is generally acceptable.",
        logic_type="no_reduction",
        threshold_json={"min_delta_mm": 0},
        requires_evidence=False,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
    Rule(
        rule_id="EXAP_AREA_001",
        clause_ref="Clause 4.2.4",
        category="area",
        parameter="area",
        description="Total door area must not exceed tested area by more than the allowed dimensional increases.",
        logic_type="derived_from_dimensions",
        threshold_json={},
        requires_evidence=False,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
    Rule(
        rule_id="EXAP_GLAZING_001",
        clause_ref="Clause 4.3.1",
        category="glazing",
        parameter="glazing",
        description="Glazed area must not exceed the tested aperture size. Maximum 25% of leaf area unless specifically tested.",
        logic_type="max_percentage",
        threshold_json={"max_percent_of_leaf": 25, "requires_fire_rated_glass": True},
        requires_evidence=True,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
    Rule(
        rule_id="EXAP_SEAL_001",
        clause_ref="Clause 4.4.1",
        category="intumescent_seal",
        parameter="intumescent_seal",
        description="Intumescent seal must be minimum 10mm x 4mm for FD30, 15mm x 4mm for FD60. Must be fitted to all closing edges.",
        logic_type="min_dimensions",
        threshold_json={"FD30_min_width_mm": 10, "FD30_min_depth_mm": 4, "FD60_min_width_mm": 15, "FD60_min_depth_mm": 4},
        requires_evidence=False,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
    Rule(
        rule_id="EXAP_HARDWARE_001",
        clause_ref="Clause 4.5.1",
        category="hardware",
        parameter="hardware",
        description="Hardware must be of equal or better fire performance to tested specification. CE/UKCA marked hardware preferred.",
        logic_type="equivalence_check",
        threshold_json={},
        requires_evidence=True,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
    Rule(
        rule_id="EXAP_CORE_001",
        clause_ref="Clause 4.6.1",
        category="core_material",
        parameter="core_material",
        description="Core material must not be changed to a material with lower fire performance without specific test evidence.",
        logic_type="equivalence_check",
        threshold_json={},
        requires_evidence=True,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
    Rule(
        rule_id="EXAP_LEAF_001",
        clause_ref="Clause 4.7.1",
        category="leaf_count",
        parameter="leaf_count",
        description="Single leaf test evidence cannot be directly applied to double leaf (pair) configurations without additional assessment.",
        logic_type="configuration_check",
        threshold_json={},
        requires_evidence=True,
        source_standard="BS 476-22 / BS EN 1634-1",
    ),
]


def _uc_rows_to_rules(rows: list[dict]) -> list[Rule]:
    """Convert UC query result rows to Rule objects."""
    rules = []
    for row in rows:
        threshold = row.get("threshold_json")
        if isinstance(threshold, str):
            try:
                threshold = json.loads(threshold)
            except json.JSONDecodeError:
                threshold = {}
        rules.append(Rule(
            rule_id=row.get("rule_id", ""),
            clause_ref=row.get("clause_ref"),
            domain=row.get("domain", "exap_fire_doors"),
            category=row.get("category", ""),
            parameter=row.get("parameter", ""),
            description=row.get("description", ""),
            logic_type=row.get("logic_type"),
            threshold_json=threshold or {},
            requires_evidence=bool(row.get("requires_evidence")),
            source_standard=row.get("source_standard"),
            notes=row.get("notes"),
        ))
    return rules


def retrieve_all_rules(domain: str = "exap_fire_doors") -> list[Rule]:
    """Retrieve all rules for a domain, with fallback."""
    try:
        rows = get_rules(domain=domain)
        if rows:
            return _uc_rows_to_rules(rows)
    except Exception as e:
        logger.warning("UC rule retrieval failed, using fallback: %s", e)
    return _FALLBACK_RULES


def retrieve_rules_for_assessment(
    baseline: Optional[DoorBaseline],
    proposed: Optional[DoorProposed],
) -> list[Rule]:
    """Retrieve rules relevant to the given parameters using LLM-based category matching."""
    all_rules = retrieve_all_rules()

    if not baseline and not proposed:
        return all_rules

    # Determine relevant categories
    categories = _determine_relevant_categories(baseline, proposed)

    # Filter rules
    relevant = [r for r in all_rules if r.category in categories or r.category == "general"]

    # Always include dimensional rules if dimensions are being changed
    if baseline and proposed:
        if proposed.height_mm or proposed.width_mm or proposed.thickness_mm:
            dim_cats = {"height", "width", "thickness", "area"}
            for r in all_rules:
                if r.category in dim_cats and r not in relevant:
                    relevant.append(r)

    return relevant if relevant else all_rules


def _determine_relevant_categories(
    baseline: Optional[DoorBaseline],
    proposed: Optional[DoorProposed],
) -> set[str]:
    """Determine which rule categories are relevant based on parameters."""
    categories: set[str] = set()

    if not proposed:
        return {"general"}

    if proposed.height_mm:
        categories.add("height")
        categories.add("area")
    if proposed.width_mm:
        categories.add("width")
        categories.add("area")
    if proposed.thickness_mm:
        categories.add("thickness")
    if proposed.glazing:
        categories.add("glazing")
    if proposed.hardware:
        categories.add("hardware")
    if proposed.intumescent_seal:
        categories.add("intumescent_seal")
    if proposed.frame:
        categories.add("frame")
    if proposed.core_material:
        categories.add("core_material")
    if proposed.facing_material:
        categories.add("facing")
    if proposed.leaf_count:
        categories.add("leaf_count")

    if not categories:
        categories.add("general")

    return categories
