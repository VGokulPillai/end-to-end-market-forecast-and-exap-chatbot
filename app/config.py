"""Application configuration - environment variables, table names, feature flags."""
from __future__ import annotations

import os
import sys

# Ensure the app directory is in the path for both local and deployed contexts
_app_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.dirname(_app_dir)
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)
if _app_dir not in sys.path:
    sys.path.insert(0, _app_dir)


# --- Databricks Connection ---
DATABRICKS_HOST = os.environ.get("DATABRICKS_HOST", "")
WAREHOUSE_ID = os.environ.get("DATABRICKS_WAREHOUSE_ID", "")
CATALOG = os.environ.get("WARWICK_CATALOG", "serverless_stable_0esuib_catalog")
SCHEMA = os.environ.get("WARWICK_SCHEMA", "warwick_quoting")
MODEL_ENDPOINT = os.environ.get("WARWICK_MODEL_ENDPOINT", "databricks-meta-llama-3-3-70b-instruct")

# --- Unity Catalog Table Names ---
TABLE_RULES = f"{CATALOG}.{SCHEMA}.exap_rules"
TABLE_PRODUCTS = f"{CATALOG}.{SCHEMA}.exap_products"
TABLE_EVIDENCE = f"{CATALOG}.{SCHEMA}.exap_test_evidence"
TABLE_SESSIONS = f"{CATALOG}.{SCHEMA}.exap_assessment_sessions"
TABLE_PARAMETERS = f"{CATALOG}.{SCHEMA}.exap_assessment_parameters"
TABLE_REPORTS = f"{CATALOG}.{SCHEMA}.exap_reports"
TABLE_AGENT_STATE = f"{CATALOG}.{SCHEMA}.exap_agent_state"
TABLE_DECISION_TREES = f"{CATALOG}.{SCHEMA}.exap_decision_trees"
TABLE_HR_TREES = f"{CATALOG}.{SCHEMA}.exap_hr_trees"
TABLE_QUALITY_TREES = f"{CATALOG}.{SCHEMA}.exap_quality_trees"
TABLE_SAFETY_TREES = f"{CATALOG}.{SCHEMA}.exap_safety_trees"

# --- Vector Search ---
VS_ENDPOINT_NAME = os.environ.get("VS_ENDPOINT_NAME", "exap-rules-vs-endpoint")
VS_INDEX_RULES = f"{CATALOG}.{SCHEMA}.exap_rules_vs_index"
VS_INDEX_EVIDENCE = f"{CATALOG}.{SCHEMA}.exap_evidence_vs_index"

# --- Feature Flags ---
ENABLE_VECTOR_SEARCH = os.environ.get("ENABLE_VECTOR_SEARCH", "false").lower() == "true"
ENABLE_WEB_SEARCH = os.environ.get("ENABLE_WEB_SEARCH", "true").lower() == "true"

# --- Market Intelligence ---
MARKET_ANALYSIS_MODEL = os.environ.get("MARKET_MODEL_ENDPOINT", MODEL_ENDPOINT)

# --- LLM Settings ---
LLM_TEMPERATURE = 0.1
LLM_MAX_TOKENS = 4096
EXTRACTION_MAX_TOKENS = 2048

# --- Verdict Labels ---
VERDICT_POSSIBLE = "POSSIBLE"
VERDICT_NOT_POSSIBLE = "NOT_POSSIBLE"
VERDICT_CONDITIONAL = "CONDITIONAL"
VERDICT_INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
VERDICT_NEEDS_LAB = "NEEDS_LAB_ASSESSMENT"

ALL_VERDICTS = [
    VERDICT_POSSIBLE,
    VERDICT_NOT_POSSIBLE,
    VERDICT_CONDITIONAL,
    VERDICT_INSUFFICIENT_EVIDENCE,
    VERDICT_NEEDS_LAB,
]

# --- Evidence Confidence ---
CONFIDENCE_HIGH = "HIGH"
CONFIDENCE_MEDIUM = "MEDIUM"
CONFIDENCE_LOW = "LOW"

# --- Intent Types ---
INTENT_SIMPLE_QA = "SIMPLE_QA"
INTENT_FULL_ASSESSMENT = "FULL_ASSESSMENT"
INTENT_EVIDENCE_SEARCH = "EVIDENCE_SEARCH"
INTENT_PRODUCT_LOOKUP = "PRODUCT_LOOKUP"
INTENT_FOLLOW_UP = "FOLLOW_UP_RESPONSE"
INTENT_REPORT = "REPORT_GENERATION"

# --- Disclaimer ---
DISCLAIMER = (
    "This automated EXAP assessment is a decision-support tool only. "
    "It does not replace assessment by an approved testing laboratory, "
    "certification body, notified body, approved body, or qualified fire "
    "safety professional. Final compliance must be confirmed against the "
    "applicable licensed standards, test evidence, classification reports, "
    "EXAP reports, and regulatory requirements."
)

# --- Rule Pack (cookie-cutter config) ---
RULE_PACK = {
    "id": "exap_fire_doors",
    "domain": "fire_door_assessment",
    "parameter_schema": "DoorBaseline",
    "rule_table": TABLE_RULES,
    "evidence_table": TABLE_EVIDENCE,
    "report_template": "exap",
    "verdict_labels": ALL_VERDICTS,
}
