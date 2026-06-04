"""Seed comprehensive Quality Management decision tree nodes."""
from __future__ import annotations

import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_here))

from config import CATALOG, SCHEMA, TABLE_QUALITY_TREES

NODES = [
    # ========== ROOT ==========
    {
        "node_id": "ROOT",
        "parent_node_id": None,
        "category": "all",
        "bot_prompt": "What quality management process do you need?",
        "node_type": "root",
        "options_json": json.dumps([
            "Non-Conformance Report (NCR)",
            "Internal Audit",
            "Corrective Action (CAPA)",
            "Supplier Quality Assessment",
            "Customer Complaint",
            "Document Control",
            "Management Review",
            "Measurement System Analysis",
            "ISO Compliance Check",
            "Continuous Improvement",
        ]),
        "value_config_json": None,
        "action_type": None,
        "next_nodes_json": json.dumps({
            "Non-Conformance Report (NCR)": "NCR_1.0",
            "Internal Audit": "AUD_1.0",
            "Corrective Action (CAPA)": "CAP_1.0",
            "Supplier Quality Assessment": "SUP_1.0",
            "Customer Complaint": "COM_1.0",
            "Document Control": "DOC_1.0",
            "Management Review": "MGT_1.0",
            "Measurement System Analysis": "MSA_1.0",
            "ISO Compliance Check": "ISO_1.0",
            "Continuous Improvement": "CI_1.0",
        }),
        "is_active": True,
        "display_order": 0,
    },

    # ========== NCR ==========
    {"node_id": "NCR_1.0", "parent_node_id": "ROOT", "category": "ncr", "bot_prompt": "Type of non-conformance?", "node_type": "option_select", "options_json": json.dumps(["Product Non-Conformance", "Process Non-Conformance", "System Non-Conformance", "Supplier Non-Conformance", "Customer-Reported Defect"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "NCR_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "NCR_1.1", "parent_node_id": "NCR_1.0", "category": "ncr", "bot_prompt": "Severity classification?", "node_type": "option_select", "options_json": json.dumps(["Critical (Safety / Regulatory)", "Major (Functional Impact)", "Minor (Cosmetic / Administrative)", "Observation"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "NCR_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "NCR_1.2", "parent_node_id": "NCR_1.1", "category": "ncr", "bot_prompt": "Description of the non-conformance", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "description", "label": "Description", "unit": "", "target": "baseline", "placeholder": "What was found, where, when, quantity affected"}), "action_type": None, "next_nodes_json": json.dumps({"default": "NCR_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "NCR_1.3", "parent_node_id": "NCR_1.2", "category": "ncr", "bot_prompt": "Product/Part affected (batch, serial, or job reference)", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "product_ref", "label": "Reference", "unit": "", "target": "baseline", "placeholder": "e.g., Batch 2024-B105, Job J-4521"}), "action_type": None, "next_nodes_json": json.dumps({"default": "NCR_1.4"}), "is_active": True, "display_order": 4},
    {"node_id": "NCR_1.4", "parent_node_id": "NCR_1.3", "category": "ncr", "bot_prompt": "Immediate containment action taken?", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "containment", "label": "Containment", "unit": "", "target": "baseline", "placeholder": "e.g., Quarantined stock, stopped production line"}), "action_type": None, "next_nodes_json": json.dumps({"default": "NCR_2.0"}), "is_active": True, "display_order": 5},
    {"node_id": "NCR_2.0", "parent_node_id": "NCR_1.4", "category": "ncr", "bot_prompt": "Creating NCR and initiating root cause analysis...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "create_ncr", "next_nodes_json": None, "is_active": True, "display_order": 6},

    # ========== INTERNAL AUDIT ==========
    {"node_id": "AUD_1.0", "parent_node_id": "ROOT", "category": "audit", "bot_prompt": "Audit type?", "node_type": "option_select", "options_json": json.dumps(["ISO 9001 System Audit", "Process Audit", "Product Audit", "Supplier Audit", "Pre-Assessment (Certification)", "Surveillance Audit Prep"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "AUD_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "AUD_1.1", "parent_node_id": "AUD_1.0", "category": "audit", "bot_prompt": "Department / Area to audit", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "department", "label": "Area", "unit": "", "target": "baseline", "placeholder": "e.g., Production, Calibration Lab, Goods-In"}), "action_type": None, "next_nodes_json": json.dumps({"default": "AUD_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "AUD_1.2", "parent_node_id": "AUD_1.1", "category": "audit", "bot_prompt": "ISO clauses to cover (or 'all')", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "clauses", "label": "Clauses", "unit": "", "target": "baseline", "placeholder": "e.g., 7.1.5 (Monitoring), 8.5 (Production), or 'all'"}), "action_type": None, "next_nodes_json": json.dumps({"default": "AUD_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "AUD_1.3", "parent_node_id": "AUD_1.2", "category": "audit", "bot_prompt": "Proposed audit date", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "audit_date", "label": "Date", "unit": "", "target": "baseline", "placeholder": "DD/MM/YYYY"}), "action_type": None, "next_nodes_json": json.dumps({"default": "AUD_2.0"}), "is_active": True, "display_order": 4},
    {"node_id": "AUD_2.0", "parent_node_id": "AUD_1.3", "category": "audit", "bot_prompt": "Scheduling audit and generating checklist (per ISO 19011)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "schedule_audit", "next_nodes_json": None, "is_active": True, "display_order": 5},

    # ========== CAPA ==========
    {"node_id": "CAP_1.0", "parent_node_id": "ROOT", "category": "capa", "bot_prompt": "CAPA trigger?", "node_type": "option_select", "options_json": json.dumps(["NCR Follow-up", "Audit Finding", "Customer Complaint", "Trend Analysis", "Management Review Action", "Regulatory Requirement"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "CAP_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "CAP_1.1", "parent_node_id": "CAP_1.0", "category": "capa", "bot_prompt": "Reference number of the originating issue", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "reference", "label": "Source Reference", "unit": "", "target": "baseline", "placeholder": "e.g., NCR-2024-045, Audit Finding #3"}), "action_type": None, "next_nodes_json": json.dumps({"default": "CAP_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "CAP_1.2", "parent_node_id": "CAP_1.1", "category": "capa", "bot_prompt": "Root cause (or suspected root cause)", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "root_cause", "label": "Root Cause", "unit": "", "target": "baseline", "placeholder": "Describe the root cause identified (5-Why, fishbone, etc.)"}), "action_type": None, "next_nodes_json": json.dumps({"default": "CAP_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "CAP_1.3", "parent_node_id": "CAP_1.2", "category": "capa", "bot_prompt": "Proposed corrective action", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "action", "label": "Corrective Action", "unit": "", "target": "baseline", "placeholder": "What will be done to prevent recurrence"}), "action_type": None, "next_nodes_json": json.dumps({"default": "CAP_2.0"}), "is_active": True, "display_order": 4},
    {"node_id": "CAP_2.0", "parent_node_id": "CAP_1.3", "category": "capa", "bot_prompt": "Creating CAPA record and assigning actions...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "create_capa", "next_nodes_json": None, "is_active": True, "display_order": 5},

    # ========== SUPPLIER QUALITY ==========
    {"node_id": "SUP_1.0", "parent_node_id": "ROOT", "category": "supplier", "bot_prompt": "Supplier quality action?", "node_type": "option_select", "options_json": json.dumps(["New Supplier Approval", "Supplier Performance Review", "Supplier NCR", "Supplier Audit", "Supplier Development Plan", "Approved Supplier List Update"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "SUP_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "SUP_1.1", "parent_node_id": "SUP_1.0", "category": "supplier", "bot_prompt": "Supplier name", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "supplier_name", "label": "Supplier", "unit": "", "target": "baseline", "placeholder": "Supplier company name"}), "action_type": None, "next_nodes_json": json.dumps({"default": "SUP_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "SUP_1.2", "parent_node_id": "SUP_1.1", "category": "supplier", "bot_prompt": "Products/services supplied", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "products", "label": "Products/Services", "unit": "", "target": "baseline", "placeholder": "What do they supply?"}), "action_type": None, "next_nodes_json": json.dumps({"default": "SUP_2.0"}), "is_active": True, "display_order": 3},
    {"node_id": "SUP_2.0", "parent_node_id": "SUP_1.2", "category": "supplier", "bot_prompt": "Processing supplier quality assessment...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "create_ncr", "next_nodes_json": None, "is_active": True, "display_order": 4},

    # ========== CUSTOMER COMPLAINT ==========
    {"node_id": "COM_1.0", "parent_node_id": "ROOT", "category": "complaint", "bot_prompt": "Complaint category?", "node_type": "option_select", "options_json": json.dumps(["Product Defect", "Late Delivery", "Incorrect Product", "Documentation Error", "Service Issue", "Safety Concern"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "COM_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "COM_1.1", "parent_node_id": "COM_1.0", "category": "complaint", "bot_prompt": "Customer name", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "customer", "label": "Customer", "unit": "", "target": "baseline", "placeholder": "Customer company name"}), "action_type": None, "next_nodes_json": json.dumps({"default": "COM_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "COM_1.2", "parent_node_id": "COM_1.1", "category": "complaint", "bot_prompt": "Description of the complaint", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "description", "label": "Description", "unit": "", "target": "baseline", "placeholder": "Full details of the customer complaint"}), "action_type": None, "next_nodes_json": json.dumps({"default": "COM_2.0"}), "is_active": True, "display_order": 3},
    {"node_id": "COM_2.0", "parent_node_id": "COM_1.2", "category": "complaint", "bot_prompt": "Logging customer complaint and initiating investigation...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "create_ncr", "next_nodes_json": None, "is_active": True, "display_order": 4},

    # ========== DOCUMENT CONTROL ==========
    {"node_id": "DOC_1.0", "parent_node_id": "ROOT", "category": "document_control", "bot_prompt": "Document control action?", "node_type": "option_select", "options_json": json.dumps(["Create New Document", "Revise Existing Document", "Obsolete a Document", "Document Distribution", "Record Retention Query"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "DOC_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "DOC_1.1", "parent_node_id": "DOC_1.0", "category": "document_control", "bot_prompt": "Document title and reference number", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "doc_ref", "label": "Document", "unit": "", "target": "baseline", "placeholder": "e.g., SOP-QA-012 Calibration Procedure"}), "action_type": None, "next_nodes_json": json.dumps({"default": "DOC_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "DOC_2.0", "parent_node_id": "DOC_1.1", "category": "document_control", "bot_prompt": "Processing document control request (ISO 9001 Clause 7.5)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "check_compliance", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== MANAGEMENT REVIEW ==========
    {"node_id": "MGT_1.0", "parent_node_id": "ROOT", "category": "management_review", "bot_prompt": "Management review topic?", "node_type": "option_select", "options_json": json.dumps(["Schedule Management Review", "Prepare Review Inputs", "Quality Objectives Status", "KPI Dashboard", "Previous Actions Review"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "MGT_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "MGT_1.1", "parent_node_id": "MGT_1.0", "category": "management_review", "bot_prompt": "Review period", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "period", "label": "Period", "unit": "", "target": "baseline", "placeholder": "e.g., Q1 2026, Jan-Jun 2026"}), "action_type": None, "next_nodes_json": json.dumps({"default": "MGT_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "MGT_2.0", "parent_node_id": "MGT_1.1", "category": "management_review", "bot_prompt": "Compiling management review data (ISO 9001 Clause 9.3)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "check_compliance", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== MSA ==========
    {"node_id": "MSA_1.0", "parent_node_id": "ROOT", "category": "msa", "bot_prompt": "Measurement system analysis type?", "node_type": "option_select", "options_json": json.dumps(["Gauge R&R Study", "Calibration Due", "New Equipment Qualification", "Measurement Uncertainty", "Calibration Certificate Review"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "MSA_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "MSA_1.1", "parent_node_id": "MSA_1.0", "category": "msa", "bot_prompt": "Equipment / gauge identification", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "equipment", "label": "Equipment", "unit": "", "target": "baseline", "placeholder": "e.g., Micrometer ID-CAL-0045"}), "action_type": None, "next_nodes_json": json.dumps({"default": "MSA_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "MSA_2.0", "parent_node_id": "MSA_1.1", "category": "msa", "bot_prompt": "Processing measurement system request (ISO 9001 Clause 7.1.5)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "check_compliance", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== ISO COMPLIANCE ==========
    {"node_id": "ISO_1.0", "parent_node_id": "ROOT", "category": "iso", "bot_prompt": "Which ISO standard to check against?", "node_type": "option_select", "options_json": json.dumps(["ISO 9001:2015 (Quality)", "ISO 14001:2015 (Environmental)", "ISO 45001:2018 (OH&S)", "ISO/IEC 17025 (Testing Labs)", "AS9100 (Aerospace)", "IATF 16949 (Automotive)"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "ISO_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "ISO_1.1", "parent_node_id": "ISO_1.0", "category": "iso", "bot_prompt": "Which clause or requirement needs checking?", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "clause", "label": "Clause", "unit": "", "target": "baseline", "placeholder": "e.g., 8.5.1 Production Control, or describe the requirement"}), "action_type": None, "next_nodes_json": json.dumps({"default": "ISO_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "ISO_2.0", "parent_node_id": "ISO_1.1", "category": "iso", "bot_prompt": "Checking compliance status and searching for guidance...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "check_compliance", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== CONTINUOUS IMPROVEMENT ==========
    {"node_id": "CI_1.0", "parent_node_id": "ROOT", "category": "improvement", "bot_prompt": "Improvement initiative type?", "node_type": "option_select", "options_json": json.dumps(["Kaizen Event", "Process Improvement Suggestion", "Waste Reduction (Lean)", "Error-Proofing (Poka-Yoke)", "Value Stream Mapping", "Six Sigma Project"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "CI_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "CI_1.1", "parent_node_id": "CI_1.0", "category": "improvement", "bot_prompt": "Describe the improvement opportunity", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "opportunity", "label": "Improvement", "unit": "", "target": "baseline", "placeholder": "What process/area and what improvement is proposed?"}), "action_type": None, "next_nodes_json": json.dumps({"default": "CI_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "CI_2.0", "parent_node_id": "CI_1.1", "category": "improvement", "bot_prompt": "Logging improvement initiative...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "create_capa", "next_nodes_json": None, "is_active": True, "display_order": 3},
]


def get_seed_sql() -> str:
    table = TABLE_QUALITY_TREES
    values = []
    for node in NODES:
        opts = f"'{node['options_json']}'" if node["options_json"] else "NULL"
        vc = f"'{node['value_config_json']}'" if node["value_config_json"] else "NULL"
        at = f"'{node['action_type']}'" if node["action_type"] else "NULL"
        nn = f"'{node['next_nodes_json']}'" if node["next_nodes_json"] else "NULL"
        pid = f"'{node['parent_node_id']}'" if node["parent_node_id"] else "NULL"
        values.append(
            f"('{node['node_id']}', {pid}, '{node['category']}', "
            f"'{node['bot_prompt'].replace(chr(39), chr(39)+chr(39))}', '{node['node_type']}', "
            f"{opts}, {vc}, {at}, {nn}, {node['is_active']}, {node['display_order']})"
        )
    return f"INSERT INTO {table} VALUES\n" + ",\n".join(values) + ";"


if __name__ == "__main__":
    print(f"Quality tree: {len(NODES)} nodes")
