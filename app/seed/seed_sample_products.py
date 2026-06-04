"""Seed script for EXAP products table with sample data."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

CATALOG = "serverless_stable_0esuib_catalog"
SCHEMA = "warwick_quoting"
TABLE = f"{CATALOG}.{SCHEMA}.exap_products"

PRODUCTS = [
    {
        "product_id": "PROD_001",
        "manufacturer": "Halspan",
        "product_name": "Halspan FD30 Blank",
        "product_range": "Halspan Performance",
        "fire_rating": "FD30",
        "fire_rating_minutes": 30,
        "baseline_height_mm": 2040,
        "baseline_width_mm": 926,
        "baseline_thickness_mm": 44,
        "leaf_count": 1,
        "core_material": "Solid particleboard",
        "facing_material": "Hardboard",
        "intumescent_seal_spec": "15mm x 4mm Therm-A-Seal",
        "test_reference": "WF Report 123456",
        "certification_body": "Warringtonfire",
        "exap_report_ref": "EXAP-HAL-001",
        "notes": "Standard blank for paint or veneer finish",
    },
    {
        "product_id": "PROD_002",
        "manufacturer": "Halspan",
        "product_name": "Halspan FD60 Blank",
        "product_range": "Halspan Performance",
        "fire_rating": "FD60",
        "fire_rating_minutes": 60,
        "baseline_height_mm": 2040,
        "baseline_width_mm": 926,
        "baseline_thickness_mm": 54,
        "leaf_count": 1,
        "core_material": "Solid particleboard with mineral insert",
        "facing_material": "Hardboard",
        "intumescent_seal_spec": "20mm x 4mm Therm-A-Seal",
        "test_reference": "WF Report 123457",
        "certification_body": "Warringtonfire",
        "exap_report_ref": "EXAP-HAL-002",
        "notes": "60 minute integrity rating",
    },
    {
        "product_id": "PROD_003",
        "manufacturer": "Premdor",
        "product_name": "Premdor FD30 Flush",
        "product_range": "Premdor Interior Fire Doors",
        "fire_rating": "FD30",
        "fire_rating_minutes": 30,
        "baseline_height_mm": 1981,
        "baseline_width_mm": 838,
        "baseline_thickness_mm": 44,
        "leaf_count": 1,
        "core_material": "Solid timber core",
        "facing_material": "Plywood",
        "intumescent_seal_spec": "10mm x 4mm",
        "test_reference": "BM TRADA TF-12345",
        "certification_body": "BM TRADA",
        "exap_report_ref": "EXAP-PRE-001",
        "notes": "Standard metric sizes available",
    },
    {
        "product_id": "PROD_004",
        "manufacturer": "Jeld-Wen",
        "product_name": "Jeld-Wen Internal FD30",
        "product_range": "Jeld-Wen Fire Doors",
        "fire_rating": "FD30",
        "fire_rating_minutes": 30,
        "baseline_height_mm": 1981,
        "baseline_width_mm": 762,
        "baseline_thickness_mm": 44,
        "leaf_count": 1,
        "core_material": "Particleboard",
        "facing_material": "MDF skin",
        "intumescent_seal_spec": "10mm x 4mm intumescent strip",
        "test_reference": "TRADA Q-MARK FM12345",
        "certification_body": "BM TRADA",
        "exap_report_ref": "EXAP-JW-001",
        "notes": None,
    },
    {
        "product_id": "PROD_005",
        "manufacturer": "Moralt",
        "product_name": "Moralt FireSmoke FD60",
        "product_range": "Moralt FireSmoke",
        "fire_rating": "FD60",
        "fire_rating_minutes": 60,
        "baseline_height_mm": 2100,
        "baseline_width_mm": 900,
        "baseline_thickness_mm": 54,
        "leaf_count": 1,
        "core_material": "Honeycomb with mineral wool",
        "facing_material": "MDF",
        "intumescent_seal_spec": "15mm x 4mm combined smoke seal",
        "test_reference": "IBS Report M-FD60-001",
        "certification_body": "IBS",
        "exap_report_ref": "EXAP-MOR-001",
        "notes": "Lightweight construction suitable for glazing",
    },
]


def seed():
    """Seed the products table."""
    from databricks.sdk import WorkspaceClient

    w = WorkspaceClient()
    warehouse_id = os.environ.get("DATABRICKS_WAREHOUSE_ID", "")

    for product in PRODUCTS:
        notes_val = f"'{product['notes']}'" if product["notes"] else "NULL"
        sql = f"""
        MERGE INTO {TABLE} t
        USING (SELECT '{product["product_id"]}' AS product_id) s
        ON t.product_id = s.product_id
        WHEN NOT MATCHED THEN INSERT
            (product_id, manufacturer, product_name, product_range, fire_rating,
             fire_rating_minutes, baseline_height_mm, baseline_width_mm, baseline_thickness_mm,
             leaf_count, core_material, facing_material, intumescent_seal_spec,
             test_reference, certification_body, exap_report_ref, notes)
        VALUES
            ('{product["product_id"]}', '{product["manufacturer"]}', '{product["product_name"]}',
             '{product["product_range"]}', '{product["fire_rating"]}', {product["fire_rating_minutes"]},
             {product["baseline_height_mm"]}, {product["baseline_width_mm"]}, {product["baseline_thickness_mm"]},
             {product["leaf_count"]}, '{product["core_material"]}', '{product["facing_material"]}',
             '{product["intumescent_seal_spec"]}', '{product["test_reference"]}',
             '{product["certification_body"]}', '{product["exap_report_ref"]}', {notes_val})
        """
        try:
            w.statement_execution.execute_statement(
                statement=sql,
                warehouse_id=warehouse_id,
                wait_timeout="50s",
            )
            print(f"  ✓ {product['product_id']} - {product['product_name']}")
        except Exception as e:
            print(f"  ✗ {product['product_id']}: {e}")

    print(f"\nSeeded {len(PRODUCTS)} products into {TABLE}")


if __name__ == "__main__":
    seed()
