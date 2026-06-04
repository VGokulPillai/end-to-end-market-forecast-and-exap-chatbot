"""Rules browser API - country and category based rule lookup."""
from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Query

from app.config import CATALOG, SCHEMA

router = APIRouter(prefix="/api/rules", tags=["rules"])
logger = logging.getLogger(__name__)

TABLE_COUNTRY_RULES = f"{CATALOG}.{SCHEMA}.exap_country_rules"
TABLE_STANDARDS = f"{CATALOG}.{SCHEMA}.exap_standards"
TABLE_CATEGORIES = f"{CATALOG}.{SCHEMA}.exap_product_categories"


def _execute_sql(sql: str) -> list[dict]:
    """Execute SQL via the shared UC repository."""
    try:
        from app.repositories.uc_repository import execute_sql
        return execute_sql(sql)
    except Exception as e:
        logger.warning("SQL execution failed: %s", e)
    return []


@router.get("/countries")
async def get_countries():
    """Get all countries with rule coverage counts."""
    sql = f"""
    SELECT country_code, country_name, COUNT(*) as rule_count,
           COUNT(DISTINCT product_category) as category_count
    FROM {TABLE_COUNTRY_RULES}
    GROUP BY country_code, country_name
    ORDER BY rule_count DESC
    """
    rows = _execute_sql(sql)
    if not rows:
        return _fallback_countries()
    return {"countries": rows}


@router.get("/categories")
async def get_categories():
    """Get all product categories."""
    sql = f"SELECT * FROM {TABLE_CATEGORIES} ORDER BY category_name"
    rows = _execute_sql(sql)
    if not rows:
        return _fallback_categories()
    return {"categories": rows}


@router.get("/standards")
async def get_standards(country_code: Optional[str] = Query(None)):
    """Get standards, optionally filtered by country."""
    where = f"WHERE country_code = '{country_code}' OR country_code = 'EU'" if country_code else ""
    sql = f"SELECT * FROM {TABLE_STANDARDS} {where} ORDER BY standard_ref"
    rows = _execute_sql(sql)
    return {"standards": rows}


@router.get("/by-country/{country_code}")
async def get_rules_by_country(country_code: str, category: Optional[str] = Query(None)):
    """Get all rules for a specific country, optionally filtered by category."""
    where = f"WHERE country_code = '{country_code}'"
    if category:
        where += f" AND product_category = '{category}'"
    sql = f"SELECT * FROM {TABLE_COUNTRY_RULES} {where} ORDER BY product_category, parameter"
    rows = _execute_sql(sql)
    if not rows:
        rows = _fallback_rules_by_country(country_code, category)
    return {"country_code": country_code, "rules": rows}


@router.get("/by-category/{category}")
async def get_rules_by_category(category: str, country_code: Optional[str] = Query(None)):
    """Get all rules for a specific product category across countries."""
    where = f"WHERE product_category = '{category}'"
    if country_code:
        where += f" AND country_code = '{country_code}'"
    sql = f"SELECT * FROM {TABLE_COUNTRY_RULES} {where} ORDER BY country_code, parameter"
    rows = _execute_sql(sql)
    if not rows:
        rows = _fallback_rules_by_category(category, country_code)
    return {"category": category, "rules": rows}


@router.get("/compare")
async def compare_rules(parameter: str, countries: str = Query(..., description="Comma-separated country codes")):
    """Compare a specific parameter rule across multiple countries."""
    country_list = [c.strip().upper() for c in countries.split(",")]
    in_clause = ", ".join(f"'{c}'" for c in country_list)
    sql = f"""
    SELECT country_code, country_name, standard_ref, parameter, description,
           logic_type, threshold_json, applies_to, notes
    FROM {TABLE_COUNTRY_RULES}
    WHERE parameter = '{parameter}' AND country_code IN ({in_clause})
    ORDER BY country_code
    """
    rows = _execute_sql(sql)
    return {"parameter": parameter, "countries": country_list, "comparison": rows}


def _fallback_countries():
    """Hardcoded fallback when UC is unavailable."""
    return {"countries": [
        {"country_code": "GB", "country_name": "United Kingdom", "rule_count": "13", "category_count": "5"},
        {"country_code": "DE", "country_name": "Germany", "rule_count": "8", "category_count": "3"},
        {"country_code": "FR", "country_name": "France", "rule_count": "5", "category_count": "3"},
        {"country_code": "IE", "country_name": "Ireland", "rule_count": "2", "category_count": "1"},
        {"country_code": "NL", "country_name": "Netherlands", "rule_count": "2", "category_count": "1"},
        {"country_code": "BE", "country_name": "Belgium", "rule_count": "1", "category_count": "1"},
        {"country_code": "ES", "country_name": "Spain", "rule_count": "2", "category_count": "1"},
        {"country_code": "IT", "country_name": "Italy", "rule_count": "2", "category_count": "1"},
        {"country_code": "SE", "country_name": "Sweden", "rule_count": "2", "category_count": "1"},
        {"country_code": "NO", "country_name": "Norway", "rule_count": "1", "category_count": "1"},
        {"country_code": "DK", "country_name": "Denmark", "rule_count": "1", "category_count": "1"},
        {"country_code": "FI", "country_name": "Finland", "rule_count": "1", "category_count": "1"},
        {"country_code": "PL", "country_name": "Poland", "rule_count": "1", "category_count": "1"},
        {"country_code": "CZ", "country_name": "Czech Republic", "rule_count": "1", "category_count": "1"},
        {"country_code": "AT", "country_name": "Austria", "rule_count": "1", "category_count": "1"},
        {"country_code": "CH", "country_name": "Switzerland", "rule_count": "1", "category_count": "1"},
        {"country_code": "PT", "country_name": "Portugal", "rule_count": "1", "category_count": "1"},
        {"country_code": "AU", "country_name": "Australia", "rule_count": "2", "category_count": "1"},
        {"country_code": "AE", "country_name": "United Arab Emirates", "rule_count": "1", "category_count": "1"},
    ]}


def _fallback_categories():
    """Hardcoded fallback when UC is unavailable."""
    return {"categories": [
        {"category_id": "CAT_DOORS", "category_name": "Fire Doors", "icon": "door"},
        {"category_id": "CAT_PARTITIONS", "category_name": "Partitions & Walls", "icon": "wall"},
        {"category_id": "CAT_DUCTWORK", "category_name": "Ductwork & Dampers", "icon": "duct"},
        {"category_id": "CAT_GLAZING", "category_name": "Fire-rated Glazing", "icon": "glass"},
        {"category_id": "CAT_FLOORS", "category_name": "Floors & Ceilings", "icon": "floor"},
        {"category_id": "CAT_PENETRATIONS", "category_name": "Penetration Seals", "icon": "seal"},
        {"category_id": "CAT_STRUCTURAL", "category_name": "Structural Fire Protection", "icon": "structure"},
        {"category_id": "CAT_CURTAINWALL", "category_name": "Curtain Walls & Facades", "icon": "facade"},
    ]}


# ============================================================
# COMPREHENSIVE FALLBACK RULES DATA
# ============================================================

_FALLBACK_RULES = [
    # United Kingdom - Doors
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "height_increase", "description": "Maximum height increase from tested size", "standard_ref": "BS EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "FD30"}', "applies_to": "single_leaf", "notes": "Per Table A.1 of EN 15269-2"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "height_increase", "description": "Maximum height increase FD60", "standard_ref": "BS EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "FD60"}', "applies_to": "single_leaf", "notes": "More restrictive for higher ratings"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "width_increase", "description": "Maximum width increase from tested size", "standard_ref": "BS EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "FD30"}', "applies_to": "single_leaf", "notes": "Per Table A.1"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "width_increase", "description": "Maximum width increase FD60", "standard_ref": "BS EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 50, "fire_rating": "FD60"}', "applies_to": "single_leaf", "notes": "More restrictive for higher ratings"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "thickness_reduction", "description": "Minimum thickness allowed", "standard_ref": "BS EN 15269-2", "logic_type": "min_value", "threshold_json": '{"min_mm": 40}', "applies_to": "all", "notes": "Must not go below tested thickness"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "max_leaf_area", "description": "Maximum leaf area for FD30 single leaf", "standard_ref": "BS EN 15269-2", "logic_type": "max_value", "threshold_json": '{"max_m2": 2.56, "fire_rating": "FD30"}', "applies_to": "single_leaf", "notes": "Height x Width must not exceed threshold"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "height_decrease", "description": "Maximum height reduction from tested size", "standard_ref": "BS EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 300, "fire_rating": "FD30"}', "applies_to": "single_leaf", "notes": "Reduction is more permissive than increase"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "width_decrease", "description": "Maximum width reduction", "standard_ref": "BS EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 200, "fire_rating": "FD30"}', "applies_to": "single_leaf", "notes": "Reduction from tested width"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "intumescent_seal", "description": "Intumescent seal minimum spec for height increase", "standard_ref": "BS EN 15269-2", "logic_type": "min_value", "threshold_json": '{"min_width_mm": 10, "min_depth_mm": 4}', "applies_to": "all", "notes": "Seal must meet minimum specification if increasing from tested size"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "double_leaf_height", "description": "Height increase for double leaf doors", "standard_ref": "BS EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "FD30"}', "applies_to": "double_leaf", "notes": "More restrictive than single leaf"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "glazing_aperture", "description": "Maximum glazing aperture area", "standard_ref": "BS EN 15269-2", "logic_type": "max_value", "threshold_json": '{"max_m2": 0.5, "fire_rating": "FD30"}', "applies_to": "single_leaf", "notes": "Per tested glazing configuration"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "frame_depth", "description": "Frame depth minimum", "standard_ref": "BS EN 15269-2", "logic_type": "min_value", "threshold_json": '{"min_mm": 70}', "applies_to": "all", "notes": "Frame must be at least as deep as tested"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "doors", "parameter": "gap_clearance", "description": "Maximum gap between leaf and frame", "standard_ref": "BS EN 15269-2", "logic_type": "max_value", "threshold_json": '{"max_mm": 3}', "applies_to": "all", "notes": "Measured with leaf closed"},
    # United Kingdom - Partitions
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "partitions", "parameter": "height_extension", "description": "Maximum wall height extension", "standard_ref": "BS EN 15725", "logic_type": "max_delta", "threshold_json": '{"max_mm": 500}', "applies_to": "all", "notes": "From tested height"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "partitions", "parameter": "stud_spacing", "description": "Maximum stud spacing change", "standard_ref": "BS EN 15725", "logic_type": "max_value", "threshold_json": '{"max_mm": 600}', "applies_to": "all", "notes": "C-stud centres"},
    # United Kingdom - Glazing
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "glazing", "parameter": "pane_height", "description": "Maximum pane height", "standard_ref": "BS EN 15254-4", "logic_type": "max_value", "threshold_json": '{"max_mm": 2500}', "applies_to": "all", "notes": "Individual pane height"},
    {"country_code": "GB", "country_name": "United Kingdom", "product_category": "glazing", "parameter": "pane_width", "description": "Maximum pane width", "standard_ref": "BS EN 15254-4", "logic_type": "max_value", "threshold_json": '{"max_mm": 1500}', "applies_to": "all", "notes": "Individual pane width"},
    # Germany - Doors
    {"country_code": "DE", "country_name": "Germany", "product_category": "doors", "parameter": "height_increase", "description": "Max height increase T30 single leaf", "standard_ref": "DIN EN 15269-2/NA", "logic_type": "max_delta", "threshold_json": '{"max_mm": 125, "fire_rating": "T30"}', "applies_to": "single_leaf", "notes": "German national annex limits"},
    {"country_code": "DE", "country_name": "Germany", "product_category": "doors", "parameter": "height_increase", "description": "Max height increase T60", "standard_ref": "DIN EN 15269-2/NA", "logic_type": "max_delta", "threshold_json": '{"max_mm": 75, "fire_rating": "T60"}', "applies_to": "single_leaf", "notes": "German NA is more restrictive"},
    {"country_code": "DE", "country_name": "Germany", "product_category": "doors", "parameter": "width_increase", "description": "Max width increase T30", "standard_ref": "DIN EN 15269-2/NA", "logic_type": "max_delta", "threshold_json": '{"max_mm": 75, "fire_rating": "T30"}', "applies_to": "single_leaf", "notes": "Per German national annex"},
    {"country_code": "DE", "country_name": "Germany", "product_category": "doors", "parameter": "width_increase", "description": "Max width increase T60", "standard_ref": "DIN EN 15269-2/NA", "logic_type": "max_delta", "threshold_json": '{"max_mm": 50, "fire_rating": "T60"}', "applies_to": "single_leaf", "notes": "Very restrictive for T60"},
    {"country_code": "DE", "country_name": "Germany", "product_category": "doors", "parameter": "max_leaf_area", "description": "Maximum leaf area T30", "standard_ref": "DIN EN 15269-2/NA", "logic_type": "max_value", "threshold_json": '{"max_m2": 2.4}', "applies_to": "single_leaf", "notes": "German area limit"},
    {"country_code": "DE", "country_name": "Germany", "product_category": "doors", "parameter": "thickness_reduction", "description": "Thickness must match tested", "standard_ref": "DIN EN 15269-2/NA", "logic_type": "exact_match", "threshold_json": '{"tolerance_mm": 0}', "applies_to": "all", "notes": "No thickness reduction allowed in Germany"},
    # Germany - Partitions
    {"country_code": "DE", "country_name": "Germany", "product_category": "partitions", "parameter": "height_extension", "description": "Wall height extension EI90", "standard_ref": "DIN EN 15725/NA", "logic_type": "max_delta", "threshold_json": '{"max_mm": 300}', "applies_to": "all", "notes": "More restrictive than harmonised standard"},
    {"country_code": "DE", "country_name": "Germany", "product_category": "partitions", "parameter": "stud_spacing", "description": "Maximum stud centres", "standard_ref": "DIN EN 15725/NA", "logic_type": "max_value", "threshold_json": '{"max_mm": 625}', "applies_to": "all", "notes": "Must not exceed tested"},
    # France - Doors
    {"country_code": "FR", "country_name": "France", "product_category": "doors", "parameter": "height_increase", "description": "Max height increase EI30", "standard_ref": "NF EN 15269-2/NA", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "French NF national annex"},
    {"country_code": "FR", "country_name": "France", "product_category": "doors", "parameter": "height_increase", "description": "Max height increase EI60", "standard_ref": "NF EN 15269-2/NA", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "EI60"}', "applies_to": "single_leaf", "notes": "French annex EI60"},
    {"country_code": "FR", "country_name": "France", "product_category": "doors", "parameter": "width_increase", "description": "Max width increase EI30", "standard_ref": "NF EN 15269-2/NA", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "French national requirements"},
    {"country_code": "FR", "country_name": "France", "product_category": "doors", "parameter": "width_increase", "description": "Max width increase EI60", "standard_ref": "NF EN 15269-2/NA", "logic_type": "max_delta", "threshold_json": '{"max_mm": 50, "fire_rating": "EI60"}', "applies_to": "single_leaf", "notes": "More restrictive for EI60"},
    {"country_code": "FR", "country_name": "France", "product_category": "doors", "parameter": "max_leaf_area", "description": "Maximum leaf area for EI30", "standard_ref": "NF EN 15269-2/NA", "logic_type": "max_value", "threshold_json": '{"max_m2": 2.5}', "applies_to": "single_leaf", "notes": "French area constraint"},
    # France - Glazing
    {"country_code": "FR", "country_name": "France", "product_category": "glazing", "parameter": "pane_area", "description": "Maximum individual pane area", "standard_ref": "NF EN 15254-4/NA", "logic_type": "max_value", "threshold_json": '{"max_m2": 2.0}', "applies_to": "all", "notes": "French limit per pane"},
    # Ireland
    {"country_code": "IE", "country_name": "Ireland", "product_category": "doors", "parameter": "height_increase", "description": "Same as UK (EN 15269-2)", "standard_ref": "IS EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "FD30"}', "applies_to": "single_leaf", "notes": "Ireland follows UK practice"},
    {"country_code": "IE", "country_name": "Ireland", "product_category": "doors", "parameter": "width_increase", "description": "Same as UK (EN 15269-2)", "standard_ref": "IS EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "FD30"}', "applies_to": "single_leaf", "notes": "Ireland follows UK practice"},
    # Netherlands
    {"country_code": "NL", "country_name": "Netherlands", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "NEN EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Follows harmonised EN"},
    {"country_code": "NL", "country_name": "Netherlands", "product_category": "doors", "parameter": "width_increase", "description": "Width increase EI30", "standard_ref": "NEN EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Follows harmonised EN"},
    # Spain
    {"country_code": "ES", "country_name": "Spain", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "UNE EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Spanish implementation of EN"},
    {"country_code": "ES", "country_name": "Spain", "product_category": "doors", "parameter": "width_increase", "description": "Width increase EI30", "standard_ref": "UNE EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Spanish implementation"},
    # Italy
    {"country_code": "IT", "country_name": "Italy", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "UNI EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Italian implementation"},
    {"country_code": "IT", "country_name": "Italy", "product_category": "doors", "parameter": "width_increase", "description": "Width increase EI30", "standard_ref": "UNI EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Italian implementation"},
    # Sweden
    {"country_code": "SE", "country_name": "Sweden", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "SS-EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Swedish implementation"},
    {"country_code": "SE", "country_name": "Sweden", "product_category": "doors", "parameter": "width_increase", "description": "Width increase EI30", "standard_ref": "SS-EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Swedish implementation"},
    # Norway
    {"country_code": "NO", "country_name": "Norway", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "NS-EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 125, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Norwegian NA more restrictive"},
    # Denmark
    {"country_code": "DK", "country_name": "Denmark", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "DS/EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Danish implementation"},
    # Finland
    {"country_code": "FI", "country_name": "Finland", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "SFS-EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Finnish implementation"},
    # Poland
    {"country_code": "PL", "country_name": "Poland", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "PN-EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Polish implementation"},
    # Czech Republic
    {"country_code": "CZ", "country_name": "Czech Republic", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "ČSN EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Czech implementation"},
    # Austria
    {"country_code": "AT", "country_name": "Austria", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "ÖNORM EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 125, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Austrian NA follows German approach"},
    # Switzerland
    {"country_code": "CH", "country_name": "Switzerland", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "SN EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 125, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Swiss NA follows German approach"},
    # Belgium
    {"country_code": "BE", "country_name": "Belgium", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "NBN EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Belgian implementation"},
    # Portugal
    {"country_code": "PT", "country_name": "Portugal", "product_category": "doors", "parameter": "height_increase", "description": "Height increase EI30", "standard_ref": "NP EN 15269-2", "logic_type": "max_delta", "threshold_json": '{"max_mm": 150, "fire_rating": "EI30"}', "applies_to": "single_leaf", "notes": "Portuguese implementation"},
    # Australia
    {"country_code": "AU", "country_name": "Australia", "product_category": "doors", "parameter": "height_increase", "description": "Height increase -/60/60", "standard_ref": "AS 1905.1", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "60min"}', "applies_to": "single_leaf", "notes": "Australian standard differs from European"},
    {"country_code": "AU", "country_name": "Australia", "product_category": "doors", "parameter": "width_increase", "description": "Width increase -/60/60", "standard_ref": "AS 1905.1", "logic_type": "max_delta", "threshold_json": '{"max_mm": 50, "fire_rating": "60min"}', "applies_to": "single_leaf", "notes": "Australian standard is restrictive"},
    # UAE
    {"country_code": "AE", "country_name": "United Arab Emirates", "product_category": "doors", "parameter": "height_increase", "description": "Height increase per UAE Fire Code", "standard_ref": "UAE Fire Code (EN ref)", "logic_type": "max_delta", "threshold_json": '{"max_mm": 100, "fire_rating": "FD60"}', "applies_to": "single_leaf", "notes": "UAE references EN but with local restrictions"},
]


def _fallback_rules_by_country(country_code: str, category: Optional[str] = None) -> list[dict]:
    """Comprehensive fallback rules filtered by country (and optionally category)."""
    code = country_code.upper()
    rules = [r for r in _FALLBACK_RULES if r["country_code"] == code]
    if category:
        cat_lower = category.lower()
        rules = [r for r in rules if r["product_category"] == cat_lower]
    return rules


def _fallback_rules_by_category(category: str, country_code: Optional[str] = None) -> list[dict]:
    """Comprehensive fallback rules filtered by category (and optionally country)."""
    cat_lower = category.lower()
    rules = [r for r in _FALLBACK_RULES if r["product_category"] == cat_lower]
    if country_code:
        code = country_code.upper()
        rules = [r for r in rules if r["country_code"] == code]
    return rules
