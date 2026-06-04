"""Seed script for EXAP rules table."""
from __future__ import annotations

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

CATALOG = "serverless_stable_0esuib_catalog"
SCHEMA = "warwick_quoting"
TABLE = f"{CATALOG}.{SCHEMA}.exap_rules"

RULES = [
    {
        "rule_id": "EXAP_HEIGHT_001",
        "clause_ref": "Clause 4.2.1",
        "domain": "exap_fire_doors",
        "category": "height",
        "parameter": "height_mm",
        "description": "Maximum height increase of 100mm above tested size for single-leaf timber doors (FD30/FD60).",
        "logic_type": "max_increase",
        "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": [30, 60]}),
        "requires_evidence": False,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": "For FD90/FD120, maximum increase is typically 50mm.",
    },
    {
        "rule_id": "EXAP_HEIGHT_002",
        "clause_ref": "Clause 4.2.1(b)",
        "domain": "exap_fire_doors",
        "category": "height",
        "parameter": "height_mm",
        "description": "Maximum overall height 2400mm for single leaf FD30, 2200mm for single leaf FD60.",
        "logic_type": "max_absolute",
        "threshold_json": json.dumps({"FD30_max_mm": 2400, "FD60_max_mm": 2200}),
        "requires_evidence": False,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": None,
    },
    {
        "rule_id": "EXAP_WIDTH_001",
        "clause_ref": "Clause 4.2.2",
        "domain": "exap_fire_doors",
        "category": "width",
        "parameter": "width_mm",
        "description": "Maximum width increase of 50mm above tested size for single-leaf timber doors.",
        "logic_type": "max_increase",
        "threshold_json": json.dumps({"max_increase_mm": 50}),
        "requires_evidence": False,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": None,
    },
    {
        "rule_id": "EXAP_WIDTH_002",
        "clause_ref": "Clause 4.2.2(b)",
        "domain": "exap_fire_doors",
        "category": "width",
        "parameter": "width_mm",
        "description": "Maximum single leaf width 1200mm (FD30) or 1100mm (FD60).",
        "logic_type": "max_absolute",
        "threshold_json": json.dumps({"FD30_max_mm": 1200, "FD60_max_mm": 1100}),
        "requires_evidence": False,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": None,
    },
    {
        "rule_id": "EXAP_THICKNESS_001",
        "clause_ref": "Clause 4.2.3",
        "domain": "exap_fire_doors",
        "category": "thickness",
        "parameter": "thickness_mm",
        "description": "Leaf thickness must not be reduced below the tested thickness. Increase is generally acceptable.",
        "logic_type": "no_reduction",
        "threshold_json": json.dumps({"min_delta_mm": 0}),
        "requires_evidence": False,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": "Increases beyond 6mm may require additional assessment of hardware fixing depth.",
    },
    {
        "rule_id": "EXAP_AREA_001",
        "clause_ref": "Clause 4.2.4",
        "domain": "exap_fire_doors",
        "category": "area",
        "parameter": "area",
        "description": "Total door area must not exceed tested area by more than the allowed dimensional increases.",
        "logic_type": "derived_from_dimensions",
        "threshold_json": json.dumps({}),
        "requires_evidence": False,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": None,
    },
    {
        "rule_id": "EXAP_GLAZING_001",
        "clause_ref": "Clause 4.3.1",
        "domain": "exap_fire_doors",
        "category": "glazing",
        "parameter": "glazing",
        "description": "Glazed area must not exceed the tested aperture size. Maximum 25% of leaf area unless specifically tested.",
        "logic_type": "max_percentage",
        "threshold_json": json.dumps({"max_percent_of_leaf": 25, "requires_fire_rated_glass": True}),
        "requires_evidence": True,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": "Glass must be fire-rated to at least the same duration as the door.",
    },
    {
        "rule_id": "EXAP_GLAZING_002",
        "clause_ref": "Clause 4.3.2",
        "domain": "exap_fire_doors",
        "category": "glazing",
        "parameter": "glazing",
        "description": "Glazing beads must be hardwood or non-combustible. Minimum 20mm x 20mm section for timber beads.",
        "logic_type": "min_dimensions",
        "threshold_json": json.dumps({"min_width_mm": 20, "min_depth_mm": 20}),
        "requires_evidence": True,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": None,
    },
    {
        "rule_id": "EXAP_SEAL_001",
        "clause_ref": "Clause 4.4.1",
        "domain": "exap_fire_doors",
        "category": "intumescent_seal",
        "parameter": "intumescent_seal",
        "description": "Intumescent seal must be minimum 10mm x 4mm for FD30, 15mm x 4mm for FD60. Must be fitted to all closing edges.",
        "logic_type": "min_dimensions",
        "threshold_json": json.dumps({"FD30_min_width_mm": 10, "FD30_min_depth_mm": 4, "FD60_min_width_mm": 15, "FD60_min_depth_mm": 4}),
        "requires_evidence": False,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": "Combined intumescent/smoke seals are acceptable where demonstrated.",
    },
    {
        "rule_id": "EXAP_HARDWARE_001",
        "clause_ref": "Clause 4.5.1",
        "domain": "exap_fire_doors",
        "category": "hardware",
        "parameter": "hardware",
        "description": "Hardware must be of equal or better fire performance to tested specification. CE/UKCA marked hardware preferred.",
        "logic_type": "equivalence_check",
        "threshold_json": json.dumps({}),
        "requires_evidence": True,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": "Hardware changes are one of the most common assessment triggers.",
    },
    {
        "rule_id": "EXAP_HARDWARE_002",
        "clause_ref": "Clause 4.5.2",
        "domain": "exap_fire_doors",
        "category": "hardware",
        "parameter": "hardware",
        "description": "Letter plates maximum 250mm x 40mm aperture for FD30, not permitted for FD60+ without specific test.",
        "logic_type": "max_absolute",
        "threshold_json": json.dumps({"FD30_max_length_mm": 250, "FD30_max_width_mm": 40}),
        "requires_evidence": True,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": None,
    },
    {
        "rule_id": "EXAP_CORE_001",
        "clause_ref": "Clause 4.6.1",
        "domain": "exap_fire_doors",
        "category": "core_material",
        "parameter": "core_material",
        "description": "Core material must not be changed to a material with lower fire performance without specific test evidence.",
        "logic_type": "equivalence_check",
        "threshold_json": json.dumps({}),
        "requires_evidence": True,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": "Solid timber >= particleboard >= hollow core (fire performance hierarchy).",
    },
    {
        "rule_id": "EXAP_LEAF_001",
        "clause_ref": "Clause 4.7.1",
        "domain": "exap_fire_doors",
        "category": "leaf_count",
        "parameter": "leaf_count",
        "description": "Single leaf test evidence cannot be directly applied to double leaf (pair) configurations without additional assessment.",
        "logic_type": "configuration_check",
        "threshold_json": json.dumps({}),
        "requires_evidence": True,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": "Double leaf doors require specific meeting stile and flush bolt assessment.",
    },
    {
        "rule_id": "EXAP_FRAME_001",
        "clause_ref": "Clause 4.8.1",
        "domain": "exap_fire_doors",
        "category": "frame",
        "parameter": "frame",
        "description": "Frame rebate depth must not be less than tested. Softwood frames minimum 44mm depth for FD30, 56mm for FD60.",
        "logic_type": "min_dimensions",
        "threshold_json": json.dumps({"FD30_min_depth_mm": 44, "FD60_min_depth_mm": 56}),
        "requires_evidence": False,
        "source_standard": "BS 476-22 / BS EN 1634-1",
        "notes": None,
    },
]


def seed():
    """Seed the rules table."""
    from databricks.sdk import WorkspaceClient

    w = WorkspaceClient()
    warehouse_id = os.environ.get("DATABRICKS_WAREHOUSE_ID", "")

    # Create schema if needed
    w.statement_execution.execute_statement(
        statement=f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}",
        warehouse_id=warehouse_id,
        wait_timeout="50s",
    )

    # Create table
    ddl_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sql", "001_create_exap_tables.sql")
    with open(ddl_path) as f:
        ddl = f.read()

    # Execute each CREATE TABLE statement
    for statement in ddl.split(";"):
        statement = statement.strip()
        if statement and statement.upper().startswith("CREATE"):
            try:
                w.statement_execution.execute_statement(
                    statement=statement,
                    warehouse_id=warehouse_id,
                    wait_timeout="50s",
                )
            except Exception as e:
                print(f"DDL warning: {e}")

    # Insert rules
    for rule in RULES:
        notes_val = f"'{rule['notes']}'" if rule["notes"] else "NULL"
        sql = f"""
        MERGE INTO {TABLE} t
        USING (SELECT '{rule["rule_id"]}' AS rule_id) s
        ON t.rule_id = s.rule_id
        WHEN NOT MATCHED THEN INSERT
            (rule_id, clause_ref, domain, category, parameter, description, logic_type, threshold_json, requires_evidence, source_standard, notes)
        VALUES
            ('{rule["rule_id"]}', '{rule["clause_ref"]}', '{rule["domain"]}', '{rule["category"]}',
             '{rule["parameter"]}', '{rule["description"].replace("'", "''")}', '{rule["logic_type"]}',
             '{rule["threshold_json"].replace("'", "''")}', {rule["requires_evidence"]},
             '{rule["source_standard"]}', {notes_val})
        """
        try:
            w.statement_execution.execute_statement(
                statement=sql,
                warehouse_id=warehouse_id,
                wait_timeout="50s",
            )
            print(f"  ✓ {rule['rule_id']}")
        except Exception as e:
            print(f"  ✗ {rule['rule_id']}: {e}")

    print(f"\nSeeded {len(RULES)} rules into {TABLE}")


if __name__ == "__main__":
    seed()
