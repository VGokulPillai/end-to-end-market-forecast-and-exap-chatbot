"""Unit normalization service - converts various measurement formats to canonical units."""
from __future__ import annotations

import re
from typing import Optional


# Conversion factors to mm
_LENGTH_TO_MM = {
    "mm": 1.0,
    "cm": 10.0,
    "m": 1000.0,
    "meter": 1000.0,
    "meters": 1000.0,
    "metre": 1000.0,
    "metres": 1000.0,
    "in": 25.4,
    "inch": 25.4,
    "inches": 25.4,
    "ft": 304.8,
    "foot": 304.8,
    "feet": 304.8,
}

# Fire rating patterns
_FIRE_RATING_PATTERNS = [
    (r"FD(\d+)", lambda m: int(m.group(1))),
    (r"(\d+)\s*min(?:ute)?s?", lambda m: int(m.group(1))),
    (r"(\d+(?:\.\d+)?)\s*h(?:our)?s?", lambda m: int(float(m.group(1)) * 60)),
    (r"E(\d+)", lambda m: int(m.group(1))),
    (r"EI(\d+)", lambda m: int(m.group(1))),
    (r"EW(\d+)", lambda m: int(m.group(1))),
]


def normalize_length_to_mm(value_str: str) -> Optional[float]:
    """Parse a length string and return value in mm.

    Examples:
        "2100mm" -> 2100.0
        "2.1m" -> 2100.0
        "926 mm" -> 926.0
        "36 inches" -> 914.4
    """
    if not value_str:
        return None

    value_str = value_str.strip().lower()

    pattern = r"(\d+(?:\.\d+)?)\s*([a-z]+)"
    match = re.match(pattern, value_str)
    if match:
        number = float(match.group(1))
        unit = match.group(2)
        factor = _LENGTH_TO_MM.get(unit)
        if factor:
            return round(number * factor, 2)

    try:
        return float(value_str)
    except ValueError:
        return None


def normalize_fire_rating(value_str: str) -> Optional[int]:
    """Parse a fire rating string and return minutes.

    Examples:
        "FD30" -> 30
        "FD60" -> 60
        "30 minutes" -> 30
        "1.5 hours" -> 90
        "E30" -> 30
        "EI60" -> 60
    """
    if not value_str:
        return None

    value_str = value_str.strip()

    for pattern, extractor in _FIRE_RATING_PATTERNS:
        match = re.search(pattern, value_str, re.IGNORECASE)
        if match:
            return extractor(match)

    try:
        return int(float(value_str))
    except ValueError:
        return None


def normalize_area_to_m2(value_str: str) -> Optional[float]:
    """Parse an area string and return value in m².

    Examples:
        "1.5 m2" -> 1.5
        "1500000 mm2" -> 1.5
        "15000 cm2" -> 1.5
    """
    if not value_str:
        return None

    value_str = value_str.strip().lower()

    patterns = [
        (r"(\d+(?:\.\d+)?)\s*m2", 1.0),
        (r"(\d+(?:\.\d+)?)\s*m²", 1.0),
        (r"(\d+(?:\.\d+)?)\s*mm2", 1e-6),
        (r"(\d+(?:\.\d+)?)\s*mm²", 1e-6),
        (r"(\d+(?:\.\d+)?)\s*cm2", 1e-4),
        (r"(\d+(?:\.\d+)?)\s*cm²", 1e-4),
    ]

    for pattern, factor in patterns:
        match = re.search(pattern, value_str)
        if match:
            return round(float(match.group(1)) * factor, 6)

    try:
        return float(value_str)
    except ValueError:
        return None


def parse_numeric(value_str: str) -> Optional[float]:
    """Extract numeric value from a string, ignoring units."""
    if not value_str:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)", str(value_str))
    if match:
        return float(match.group(1))
    return None


def normalize_dimension_pair(
    baseline_str: Optional[str],
    proposed_str: Optional[str],
    unit: str = "mm",
) -> tuple[Optional[float], Optional[float]]:
    """Normalize a pair of dimension strings to the same unit."""
    if unit == "mm":
        base = normalize_length_to_mm(baseline_str) if baseline_str else None
        prop = normalize_length_to_mm(proposed_str) if proposed_str else None
    elif unit == "m2":
        base = normalize_area_to_m2(baseline_str) if baseline_str else None
        prop = normalize_area_to_m2(proposed_str) if proposed_str else None
    elif unit == "min":
        base = float(normalize_fire_rating(baseline_str)) if baseline_str else None
        prop = float(normalize_fire_rating(proposed_str)) if proposed_str else None
    else:
        base = parse_numeric(baseline_str) if baseline_str else None
        prop = parse_numeric(proposed_str) if proposed_str else None
    return base, prop
