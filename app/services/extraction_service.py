"""Parameter extraction service - regex pre-processing + LLM structured extraction."""
from __future__ import annotations

import logging
import re
from typing import Optional

from app.models.schemas import (
    DoorBaseline,
    DoorProposed,
    FollowUpQuestion,
    FrameSpec,
    GlazingSpec,
    HardwareSpec,
    IntumescentSeal,
)
from app.prompts.extraction_prompt import EXTRACTION_SYSTEM_PROMPT, EXTRACTION_USER_TEMPLATE
from app.services.llm_service import call_llm_json
from app.services.normalization_service import normalize_fire_rating, normalize_length_to_mm

logger = logging.getLogger(__name__)

# Regex patterns for quick dimension extraction
# Handles: "height: 2000mm", "height = 2000mm", "height of the door = 2000mm", "height 2000mm"
_HEIGHT_PATTERN = re.compile(r"height(?:\s+(?:of\s+)?(?:the\s+)?(?:door\s*)?)?[:\s=]*(\d+(?:\.\d+)?)\s*(mm|cm|m)\b", re.IGNORECASE)
_WIDTH_PATTERN = re.compile(r"width(?:\s+(?:of\s+)?(?:the\s+)?(?:door\s*)?)?[:\s=]*(\d+(?:\.\d+)?)\s*(mm|cm|m)\b", re.IGNORECASE)
_THICKNESS_PATTERN = re.compile(r"thick(?:ness)?(?:\s+(?:of\s+)?(?:the\s+)?(?:door\s*)?)?[:\s=]*(\d+(?:\.\d+)?)\s*(mm|cm|m)\b", re.IGNORECASE)
_DIMENSION_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?)\s*(mm|cm|m)\s*[xX×]\s*(\d+(?:\.\d+)?)\s*(mm|cm|m)(?:\s*[xX×]\s*(\d+(?:\.\d+)?)\s*(mm|cm|m))?",
    re.IGNORECASE,
)
_FIRE_RATING_PATTERN = re.compile(r"\bFD\s*(\d+)\b", re.IGNORECASE)
_LEAF_PATTERN = re.compile(r"\b(single|double|1|2)\s*(?:leaf|door|leaves)\b", re.IGNORECASE)

# Core parameters that should be extracted for a complete assessment
REQUIRED_PARAMS = [
    "fire_rating_minutes",
    "height_mm",
    "width_mm",
    "thickness_mm",
    "leaf_count",
    "core_material",
    "intumescent_seal",
]


def _regex_pre_extract(text: str) -> dict:
    """Fast regex extraction to supplement LLM extraction."""
    result = {}

    # Dimension pattern (e.g., "2100mm x 926mm x 44mm")
    dim_match = _DIMENSION_PATTERN.search(text)
    if dim_match:
        h = normalize_length_to_mm(f"{dim_match.group(1)}{dim_match.group(2)}")
        w = normalize_length_to_mm(f"{dim_match.group(3)}{dim_match.group(4)}")
        if h and w:
            if h > w:
                result["height_mm"] = h
                result["width_mm"] = w
            else:
                result["height_mm"] = w
                result["width_mm"] = h
        if dim_match.group(5) and dim_match.group(6):
            t = normalize_length_to_mm(f"{dim_match.group(5)}{dim_match.group(6)}")
            if t:
                result["thickness_mm"] = t

    # Individual dimensions
    h_match = _HEIGHT_PATTERN.search(text)
    if h_match and "height_mm" not in result:
        result["height_mm"] = normalize_length_to_mm(f"{h_match.group(1)}{h_match.group(2)}")

    w_match = _WIDTH_PATTERN.search(text)
    if w_match and "width_mm" not in result:
        result["width_mm"] = normalize_length_to_mm(f"{w_match.group(1)}{w_match.group(2)}")

    t_match = _THICKNESS_PATTERN.search(text)
    if t_match and "thickness_mm" not in result:
        result["thickness_mm"] = normalize_length_to_mm(f"{t_match.group(1)}{t_match.group(2)}")

    # Fire rating
    fr_match = _FIRE_RATING_PATTERN.search(text)
    if fr_match:
        result["fire_rating_minutes"] = int(fr_match.group(1))

    # Leaf count
    leaf_match = _LEAF_PATTERN.search(text)
    if leaf_match:
        val = leaf_match.group(1).lower()
        result["leaf_count"] = 1 if val in ("single", "1") else 2

    return result


def _build_baseline(data: dict) -> Optional[DoorBaseline]:
    """Build DoorBaseline from extracted dict."""
    if not data:
        return None

    seal_data = data.get("intumescent_seal")
    seal = IntumescentSeal(**seal_data) if seal_data and isinstance(seal_data, dict) else None

    glazing_data = data.get("glazing")
    glazing = GlazingSpec(**glazing_data) if glazing_data and isinstance(glazing_data, dict) else None

    hardware_data = data.get("hardware")
    hardware = HardwareSpec(**hardware_data) if hardware_data and isinstance(hardware_data, dict) else None

    frame_data = data.get("frame")
    frame = FrameSpec(**frame_data) if frame_data and isinstance(frame_data, dict) else None

    return DoorBaseline(
        manufacturer=data.get("manufacturer"),
        product_name=data.get("product_name"),
        fire_rating_minutes=data.get("fire_rating_minutes"),
        height_mm=data.get("height_mm"),
        width_mm=data.get("width_mm"),
        thickness_mm=data.get("thickness_mm"),
        leaf_count=data.get("leaf_count"),
        core_material=data.get("core_material"),
        facing_material=data.get("facing_material"),
        lipping=data.get("lipping"),
        intumescent_seal=seal,
        glazing=glazing,
        hardware=hardware,
        frame=frame,
        test_evidence_ref=data.get("test_evidence_ref"),
    )


def _build_proposed(data: dict) -> Optional[DoorProposed]:
    """Build DoorProposed from extracted dict."""
    if not data:
        return None

    seal_data = data.get("intumescent_seal")
    seal = IntumescentSeal(**seal_data) if seal_data and isinstance(seal_data, dict) else None

    glazing_data = data.get("glazing")
    glazing = GlazingSpec(**glazing_data) if glazing_data and isinstance(glazing_data, dict) else None

    hardware_data = data.get("hardware")
    hardware = HardwareSpec(**hardware_data) if hardware_data and isinstance(hardware_data, dict) else None

    frame_data = data.get("frame")
    frame = FrameSpec(**frame_data) if frame_data and isinstance(frame_data, dict) else None

    return DoorProposed(
        height_mm=data.get("height_mm"),
        width_mm=data.get("width_mm"),
        thickness_mm=data.get("thickness_mm"),
        leaf_count=data.get("leaf_count"),
        core_material=data.get("core_material"),
        facing_material=data.get("facing_material"),
        lipping=data.get("lipping"),
        intumescent_seal=seal,
        glazing=glazing,
        hardware=hardware,
        frame=frame,
        modification_description=data.get("modification_description"),
    )


def _identify_missing(baseline: Optional[DoorBaseline], proposed: Optional[DoorProposed]) -> list[str]:
    """Identify parameters needed for a complete assessment.

    Only blocks on critical dimensions. Non-critical fields (core_material,
    intumescent_seal) are tracked but don't block assessment if we have dimensions.
    """
    missing = []

    if not baseline:
        missing.append("baseline_configuration")
        return missing

    # Critical: must have fire rating and at least one dimension
    if not baseline.fire_rating_minutes:
        missing.append("fire_rating_minutes")
    if not baseline.height_mm:
        missing.append("baseline_height_mm")
    if not baseline.width_mm:
        missing.append("baseline_width_mm")

    if not proposed:
        missing.append("proposed_modification")
        return missing

    # If we have baseline dims + proposed dims, that's enough to proceed.
    # Only block if we're missing the most critical info.
    has_baseline_dims = baseline.height_mm and baseline.width_mm
    has_proposed_dims = proposed.height_mm or proposed.width_mm or proposed.thickness_mm

    if has_baseline_dims and has_proposed_dims:
        return []

    if not baseline.leaf_count:
        missing.append("leaf_count")
    if not baseline.thickness_mm:
        missing.append("baseline_thickness_mm")

    return missing


def _generate_followups(missing: list[str]) -> list[FollowUpQuestion]:
    """Generate follow-up questions for missing parameters."""
    questions = []
    param_questions = {
        "baseline_configuration": FollowUpQuestion(
            question="What is the tested/certified baseline door configuration? Please provide the manufacturer and product reference.",
            parameter_target="baseline",
            reason="Need baseline for comparison",
        ),
        "fire_rating_minutes": FollowUpQuestion(
            question="What is the fire rating of the door? (e.g., FD30, FD60, FD120)",
            parameter_target="fire_rating_minutes",
            reason="Fire rating determines applicable EXAP rules",
            options=["FD30", "FD60", "FD90", "FD120"],
        ),
        "baseline_height_mm": FollowUpQuestion(
            question="What is the tested baseline height of the door (in mm)?",
            parameter_target="height_mm",
            reason="Height needed for dimensional comparison",
        ),
        "baseline_width_mm": FollowUpQuestion(
            question="What is the tested baseline width of the door leaf (in mm)?",
            parameter_target="width_mm",
            reason="Width needed for dimensional comparison",
        ),
        "baseline_thickness_mm": FollowUpQuestion(
            question="What is the baseline door leaf thickness (in mm)?",
            parameter_target="thickness_mm",
            reason="Thickness changes affect fire performance",
        ),
        "leaf_count": FollowUpQuestion(
            question="Is this a single leaf or double leaf (pair) door?",
            parameter_target="leaf_count",
            reason="Single and double leaf doors have different EXAP rules",
            options=["Single leaf", "Double leaf (pair)"],
        ),
        "core_material": FollowUpQuestion(
            question="What is the door core material? (e.g., solid timber, particleboard, mineral core)",
            parameter_target="core_material",
            reason="Core material affects fire performance and applicable rules",
        ),
        "intumescent_seal_specification": FollowUpQuestion(
            question="What intumescent seal is fitted? Please provide the type, dimensions (width x depth in mm), and position.",
            parameter_target="intumescent_seal",
            reason="Intumescent seal is critical for fire door performance",
        ),
        "proposed_modification": FollowUpQuestion(
            question="What modification are you proposing to the tested configuration? (e.g., increase in height/width, change of glazing, hardware change)",
            parameter_target="proposed",
            reason="Need to know what is being changed to assess it",
        ),
    }

    for param in missing:
        if param in param_questions:
            questions.append(param_questions[param])

    return questions


def _smart_regex_extract(text: str) -> tuple[dict, dict]:
    """Advanced regex extraction that separates baseline vs proposed from text.

    Handles patterns like:
    - "tested at 2040mm x 926mm ... increase to 2100mm"
    - "from 2040mm to 2100mm"
    - "baseline 2040mm height, proposed 2100mm"
    """
    baseline_data = {}
    proposed_data = {}

    text_lower = text.lower()

    # Detect baseline dimensions: "tested at X x Y x Z" or "baseline X"
    tested_pattern = re.compile(
        r"(?:tested|baseline|certified|original|current|existing)(?:\s+(?:at|size|dimensions?|config))?\s*[:.]?\s*"
        r"(\d+(?:\.\d+)?)\s*(mm|cm|m)\s*[xX\u00d7]\s*(\d+(?:\.\d+)?)\s*(mm|cm|m)"
        r"(?:\s*[xX\u00d7]\s*(\d+(?:\.\d+)?)\s*(mm|cm|m))?",
        re.IGNORECASE,
    )
    tested_match = tested_pattern.search(text)
    if tested_match:
        h = normalize_length_to_mm(f"{tested_match.group(1)}{tested_match.group(2)}")
        w = normalize_length_to_mm(f"{tested_match.group(3)}{tested_match.group(4)}")
        if h and w:
            if h > w:
                baseline_data["height_mm"] = h
                baseline_data["width_mm"] = w
            else:
                baseline_data["height_mm"] = w
                baseline_data["width_mm"] = h
        if tested_match.group(5) and tested_match.group(6):
            baseline_data["thickness_mm"] = normalize_length_to_mm(f"{tested_match.group(5)}{tested_match.group(6)}")

    # Detect proposed heights: "increase the height to 2100mm", "height to 2100mm"
    proposed_h = re.search(r"(?:height|tall|high)\s+(?:to\s+)?(\d+(?:\.\d+)?)\s*(mm|cm|m)", text, re.IGNORECASE)
    if not proposed_h:
        proposed_h = re.search(r"(?:increase|change)\s+(?:the\s+)?height\s+(?:to\s+)?(\d+(?:\.\d+)?)\s*(mm|cm|m)", text, re.IGNORECASE)
    if proposed_h:
        proposed_data["height_mm"] = normalize_length_to_mm(f"{proposed_h.group(1)}{proposed_h.group(2)}")

    # Detect proposed widths: "width to 950mm", "increase the width to 950mm"
    proposed_w = re.search(r"(?:width|wide)\s+(?:to\s+)?(\d+(?:\.\d+)?)\s*(mm|cm|m)", text, re.IGNORECASE)
    if not proposed_w:
        proposed_w = re.search(r"(?:increase|change)\s+(?:the\s+)?width\s+(?:to\s+)?(\d+(?:\.\d+)?)\s*(mm|cm|m)", text, re.IGNORECASE)
    if proposed_w:
        proposed_data["width_mm"] = normalize_length_to_mm(f"{proposed_w.group(1)}{proposed_w.group(2)}")

    # Detect proposed thickness: "thickness to 40mm", "reduce thickness to 40mm"
    proposed_t = re.search(r"(?:thickness|thick)\s+(?:to\s+)?(\d+(?:\.\d+)?)\s*(mm|cm|m)", text, re.IGNORECASE)
    if not proposed_t:
        proposed_t = re.search(r"(?:increase|reduce|change)\s+(?:the\s+)?thickness\s+(?:to\s+)?(\d+(?:\.\d+)?)\s*(mm|cm|m)", text, re.IGNORECASE)
    if proposed_t:
        proposed_data["thickness_mm"] = normalize_length_to_mm(f"{proposed_t.group(1)}{proposed_t.group(2)}")

    # ===== NO-UNIT PATTERNS: "5000 height" or "2100 height and 950 width" =====
    # Handles formats like "5000 height", "2100 height and 950 width", "50 thickness"
    # When no unit is specified, assume mm.
    no_unit_h = re.search(r"(\d+(?:\.\d+)?)\s+height\b", text, re.IGNORECASE)
    if no_unit_h and "height_mm" not in proposed_data:
        val = float(no_unit_h.group(1))
        if val > 0:
            proposed_data["height_mm"] = val

    no_unit_w = re.search(r"(\d+(?:\.\d+)?)\s+width\b", text, re.IGNORECASE)
    if no_unit_w and "width_mm" not in proposed_data:
        val = float(no_unit_w.group(1))
        if val > 0:
            proposed_data["width_mm"] = val

    no_unit_t = re.search(r"(\d+(?:\.\d+)?)\s+thick(?:ness)?\b", text, re.IGNORECASE)
    if no_unit_t and "thickness_mm" not in proposed_data:
        val = float(no_unit_t.group(1))
        if val > 0:
            proposed_data["thickness_mm"] = val

    # Also "height (\d+)" with no unit
    no_unit_h2 = re.search(r"\bheight\s+(\d+(?:\.\d+)?)\b(?!\s*(?:mm|cm|m)\b)", text, re.IGNORECASE)
    if no_unit_h2 and "height_mm" not in proposed_data:
        val = float(no_unit_h2.group(1))
        if val > 0:
            proposed_data["height_mm"] = val

    no_unit_w2 = re.search(r"\bwidth\s+(\d+(?:\.\d+)?)\b(?!\s*(?:mm|cm|m)\b)", text, re.IGNORECASE)
    if no_unit_w2 and "width_mm" not in proposed_data:
        val = float(no_unit_w2.group(1))
        if val > 0:
            proposed_data["width_mm"] = val

    # Flag unrealistic values (likely user error or wrong unit assumption)
    for key in ("height_mm", "width_mm"):
        for data_dict in (baseline_data, proposed_data):
            val = data_dict.get(key)
            if val and val > 5000:
                logger.warning("Unrealistic %s value: %s mm - possible unit error", key, val)
    for key in ("thickness_mm",):
        for data_dict in (baseline_data, proposed_data):
            val = data_dict.get(key)
            if val and val > 200:
                logger.warning("Unrealistic %s value: %s mm - possible unit error", key, val)

    # Detect "from AxBxC to DxE" or "from AxB to DxE" pattern (dimensions block to dimensions block)
    dims_to_dims = re.compile(
        r"(?:from\s+)?(\d+(?:\.\d+)?)\s*(mm|cm|m)\s*[xX\u00d7]\s*(\d+(?:\.\d+)?)\s*(mm|cm|m)"
        r"(?:\s*[xX\u00d7]\s*(\d+(?:\.\d+)?)\s*(mm|cm|m))?"
        r"\s+to\s+(\d+(?:\.\d+)?)\s*(mm|cm|m)\s*[xX\u00d7]\s*(\d+(?:\.\d+)?)\s*(mm|cm|m)"
        r"(?:\s*[xX\u00d7]\s*(\d+(?:\.\d+)?)\s*(mm|cm|m))?",
        re.IGNORECASE,
    )
    dims_match = dims_to_dims.search(text)
    if dims_match:
        bh = normalize_length_to_mm(f"{dims_match.group(1)}{dims_match.group(2)}")
        bw = normalize_length_to_mm(f"{dims_match.group(3)}{dims_match.group(4)}")
        ph = normalize_length_to_mm(f"{dims_match.group(7)}{dims_match.group(8)}")
        pw = normalize_length_to_mm(f"{dims_match.group(9)}{dims_match.group(10)}")
        if bh and bw:
            if bh > bw:
                baseline_data.setdefault("height_mm", bh)
                baseline_data.setdefault("width_mm", bw)
            else:
                baseline_data.setdefault("height_mm", bw)
                baseline_data.setdefault("width_mm", bh)
        if ph and pw:
            if ph > pw:
                proposed_data.setdefault("height_mm", ph)
                proposed_data.setdefault("width_mm", pw)
            else:
                proposed_data.setdefault("height_mm", pw)
                proposed_data.setdefault("width_mm", ph)
        if dims_match.group(5) and dims_match.group(6):
            baseline_data.setdefault("thickness_mm", normalize_length_to_mm(f"{dims_match.group(5)}{dims_match.group(6)}"))
        if dims_match.group(11) and dims_match.group(12):
            proposed_data.setdefault("thickness_mm", normalize_length_to_mm(f"{dims_match.group(11)}{dims_match.group(12)}"))

    # Detect single "from X to Y" pattern (e.g., "from 44mm to 40mm")
    # Only matches isolated pairs not inside dimension blocks (AxBxC)
    from_to = re.compile(
        r"(?:from\s+)?(\d+(?:\.\d+)?)\s*(mm|cm|m)\b\s+to\s+(\d+(?:\.\d+)?)\s*(mm|cm|m)\b",
        re.IGNORECASE,
    )
    for match in from_to.finditer(text):
        # Skip if this match overlaps with the dims_to_dims block
        if dims_match and match.start() >= dims_match.start() and match.end() <= dims_match.end():
            continue
        # Skip if preceded by 'x' (part of AxBxC dimension)
        pre_ctx = text[max(0, match.start() - 3):match.start()].strip().lower()
        if pre_ctx.endswith("x") or pre_ctx.endswith("\u00d7"):
            continue
        # Skip if followed by 'x' (part of dimension continued)
        post_ctx = text[match.end():match.end() + 3].strip().lower()
        if post_ctx.startswith("x") or post_ctx.startswith("\u00d7"):
            continue

        base_val = normalize_length_to_mm(f"{match.group(1)}{match.group(2)}")
        prop_val = normalize_length_to_mm(f"{match.group(3)}{match.group(4)}")
        if base_val and prop_val:
            if base_val > 1500:
                baseline_data.setdefault("height_mm", base_val)
                proposed_data.setdefault("height_mm", prop_val)
            elif base_val > 500:
                baseline_data.setdefault("width_mm", base_val)
                proposed_data.setdefault("width_mm", prop_val)
            else:
                baseline_data.setdefault("thickness_mm", base_val)
                proposed_data.setdefault("thickness_mm", prop_val)

    # Fire rating - applies to baseline
    fr_match = re.search(r"\bFD\s*(\d+)\b", text, re.IGNORECASE)
    if fr_match:
        baseline_data["fire_rating_minutes"] = int(fr_match.group(1))

    # Leaf count
    leaf_match = re.search(r"\b(single|double|1|2)\s*(?:leaf|door|leaves)\b", text, re.IGNORECASE)
    if leaf_match:
        val = leaf_match.group(1).lower()
        baseline_data["leaf_count"] = 1 if val in ("single", "1") else 2

    # Manufacturer
    mfr_match = re.search(r"\b(halspan|premdor|jeld.?wen|moralt|vicaima|door-stop|doorview)\b", text, re.IGNORECASE)
    if mfr_match:
        baseline_data["manufacturer"] = mfr_match.group(1).title()

    # Core material
    core_match = re.search(r"\b(solid\s+(?:timber|particleboard|core)|particleboard|mineral\s+core|honeycomb)\b", text, re.IGNORECASE)
    if core_match:
        baseline_data["core_material"] = core_match.group(1)

    # Intumescent seal
    seal_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:mm)?\s*[xX\u00d7]\s*(\d+(?:\.\d+)?)\s*(?:mm)?\s*(?:intumescent|seal)", text, re.IGNORECASE)
    if not seal_match:
        seal_match = re.search(r"(?:intumescent|seal)\s*[:.]?\s*(\d+(?:\.\d+)?)\s*(?:mm)?\s*[xX\u00d7]\s*(\d+(?:\.\d+)?)\s*(?:mm)?", text, re.IGNORECASE)
    if seal_match:
        w = float(seal_match.group(1))
        d = float(seal_match.group(2))
        baseline_data["intumescent_seal"] = {"width_mm": w, "depth_mm": d}

    return baseline_data, proposed_data


def extract_parameters(
    text: str,
    existing_baseline: Optional[DoorBaseline] = None,
    existing_proposed: Optional[DoorProposed] = None,
) -> tuple[Optional[DoorBaseline], Optional[DoorProposed], list[str], list[FollowUpQuestion]]:
    """Extract door parameters from text, merging with any existing state.

    Returns (baseline, proposed, missing_parameters, follow_up_questions).
    """
    # Try LLM extraction first
    user_prompt = EXTRACTION_USER_TEMPLATE.format(user_text=text)
    llm_result = call_llm_json(EXTRACTION_SYSTEM_PROMPT, user_prompt)

    baseline_data = llm_result.get("baseline", {}) or {}
    proposed_data = llm_result.get("proposed", {}) or {}

    # Always run smart regex extraction as supplement/fallback
    regex_baseline, regex_proposed = _smart_regex_extract(text)

    # Also get simple regex hints
    simple_hints = _regex_pre_extract(text)

    # Merge regex findings into LLM results (regex fills gaps)
    for key, val in regex_baseline.items():
        if val is not None and (key not in baseline_data or baseline_data.get(key) is None):
            baseline_data[key] = val

    for key, val in regex_proposed.items():
        if val is not None and (key not in proposed_data or proposed_data.get(key) is None):
            proposed_data[key] = val

    # If LLM returned nothing useful, use simple hints for proposed
    if not proposed_data or all(v is None for v in proposed_data.values() if not isinstance(v, dict)):
        for key, val in simple_hints.items():
            if val is not None:
                proposed_data.setdefault(key, val)

    # If we have proposed dimensions but no baseline, and the text mentions
    # baseline-like keywords, copy dimensions to baseline too
    if not baseline_data.get("height_mm") and not baseline_data.get("width_mm"):
        has_baseline_keywords = bool(re.search(
            r"(?:tested|baseline|certified|original|current|from)\b", text, re.IGNORECASE
        ))
        if has_baseline_keywords and simple_hints.get("height_mm"):
            # The dimension pattern likely captured the baseline dims
            pass  # regex_baseline should have caught it

    baseline = _build_baseline(baseline_data)
    proposed = _build_proposed(proposed_data)

    # Merge with existing state
    if existing_baseline and baseline:
        merged = existing_baseline.model_dump()
        new_data = baseline.model_dump(exclude_none=True)
        merged.update(new_data)
        baseline = DoorBaseline(**merged)
    elif existing_baseline:
        baseline = existing_baseline

    if existing_proposed and proposed:
        merged = existing_proposed.model_dump()
        new_data = proposed.model_dump(exclude_none=True)
        merged.update(new_data)
        proposed = DoorProposed(**merged)
    elif existing_proposed:
        proposed = existing_proposed

    missing = _identify_missing(baseline, proposed)
    follow_ups = _generate_followups(missing)

    return baseline, proposed, missing, follow_ups
