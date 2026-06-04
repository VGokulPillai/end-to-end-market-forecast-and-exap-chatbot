"""Seed comprehensive HR decision tree nodes covering all major HR processes."""
from __future__ import annotations

import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_here))

from config import CATALOG, SCHEMA, TABLE_HR_TREES

NODES = [
    # ========== ROOT ==========
    {
        "node_id": "ROOT",
        "parent_node_id": None,
        "category": "all",
        "bot_prompt": "What HR process do you need help with?",
        "node_type": "root",
        "options_json": json.dumps([
            "Employee Onboarding",
            "Leave & Absence",
            "Salary & Benefits Review",
            "Flexible Working Request",
            "Grievance Procedure",
            "Disciplinary Process",
            "Performance Improvement Plan",
            "Redundancy Process",
            "Resignation & Offboarding",
            "Policy Question",
        ]),
        "value_config_json": None,
        "action_type": None,
        "next_nodes_json": json.dumps({
            "Employee Onboarding": "ONB_1.0",
            "Leave & Absence": "LEA_1.0",
            "Salary & Benefits Review": "SAL_1.0",
            "Flexible Working Request": "FLX_1.0",
            "Grievance Procedure": "GRV_1.0",
            "Disciplinary Process": "DIS_1.0",
            "Performance Improvement Plan": "PIP_1.0",
            "Redundancy Process": "RED_1.0",
            "Resignation & Offboarding": "RES_1.0",
            "Policy Question": "POL_1.0",
        }),
        "is_active": True,
        "display_order": 0,
    },

    # ========== ONBOARDING ==========
    {"node_id": "ONB_1.0", "parent_node_id": "ROOT", "category": "onboarding", "bot_prompt": "What type of onboarding?", "node_type": "option_select", "options_json": json.dumps(["New Starter (External)", "Internal Transfer", "Contractor / Agency", "Graduate / Apprentice"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "ONB_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "ONB_1.1", "parent_node_id": "ONB_1.0", "category": "onboarding", "bot_prompt": "Employee full name", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "employee_name", "label": "Full Name", "unit": "", "target": "baseline", "placeholder": "e.g., John Smith"}), "action_type": None, "next_nodes_json": json.dumps({"default": "ONB_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "ONB_1.2", "parent_node_id": "ONB_1.1", "category": "onboarding", "bot_prompt": "Department", "node_type": "option_select", "options_json": json.dumps(["Engineering", "Operations", "Sales & Marketing", "Finance", "Quality", "Health & Safety", "IT", "Administration"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "ONB_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "ONB_1.3", "parent_node_id": "ONB_1.2", "category": "onboarding", "bot_prompt": "Start date", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "start_date", "label": "Start Date", "unit": "", "target": "baseline", "placeholder": "DD/MM/YYYY"}), "action_type": None, "next_nodes_json": json.dumps({"default": "ONB_1.4"}), "is_active": True, "display_order": 4},
    {"node_id": "ONB_1.4", "parent_node_id": "ONB_1.3", "category": "onboarding", "bot_prompt": "Role / Job Title", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "job_title", "label": "Job Title", "unit": "", "target": "baseline", "placeholder": "e.g., Test Engineer"}), "action_type": None, "next_nodes_json": json.dumps({"default": "ONB_1.5"}), "is_active": True, "display_order": 5},
    {"node_id": "ONB_1.5", "parent_node_id": "ONB_1.4", "category": "onboarding", "bot_prompt": "Line Manager", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "line_manager", "label": "Line Manager", "unit": "", "target": "baseline", "placeholder": "Manager name"}), "action_type": None, "next_nodes_json": json.dumps({"default": "ONB_2.0"}), "is_active": True, "display_order": 6},
    {"node_id": "ONB_2.0", "parent_node_id": "ONB_1.5", "category": "onboarding", "bot_prompt": "Generating onboarding checklist and notifications...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_ticket", "next_nodes_json": None, "is_active": True, "display_order": 7},

    # ========== LEAVE & ABSENCE ==========
    {"node_id": "LEA_1.0", "parent_node_id": "ROOT", "category": "leave", "bot_prompt": "What type of leave?", "node_type": "option_select", "options_json": json.dumps(["Annual Leave", "Sick Leave", "Maternity / Paternity", "Parental Leave", "Compassionate Leave", "Unpaid Leave", "Study Leave", "Jury Service"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "LEA_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "LEA_1.1", "parent_node_id": "LEA_1.0", "category": "leave", "bot_prompt": "Start date of leave", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "leave_start", "label": "Start Date", "unit": "", "target": "baseline", "placeholder": "DD/MM/YYYY"}), "action_type": None, "next_nodes_json": json.dumps({"default": "LEA_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "LEA_1.2", "parent_node_id": "LEA_1.1", "category": "leave", "bot_prompt": "End date of leave (or expected return)", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "leave_end", "label": "End Date", "unit": "", "target": "baseline", "placeholder": "DD/MM/YYYY"}), "action_type": None, "next_nodes_json": json.dumps({"default": "LEA_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "LEA_1.3", "parent_node_id": "LEA_1.2", "category": "leave", "bot_prompt": "Any additional notes or reason?", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "leave_reason", "label": "Notes", "unit": "", "target": "baseline", "placeholder": "Optional - reason or context"}), "action_type": None, "next_nodes_json": json.dumps({"default": "LEA_2.0"}), "is_active": True, "display_order": 4},
    {"node_id": "LEA_2.0", "parent_node_id": "LEA_1.3", "category": "leave", "bot_prompt": "Submitting leave request...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "submit_request", "next_nodes_json": None, "is_active": True, "display_order": 5},

    # ========== SALARY & BENEFITS ==========
    {"node_id": "SAL_1.0", "parent_node_id": "ROOT", "category": "salary", "bot_prompt": "What salary/benefits matter?", "node_type": "option_select", "options_json": json.dumps(["Annual Salary Review", "Pay Rise Request", "Bonus Query", "Benefits Enrollment", "Pension Query", "Salary Sacrifice Scheme", "Company Car / Allowance"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "SAL_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "SAL_1.1", "parent_node_id": "SAL_1.0", "category": "salary", "bot_prompt": "Employee name or ID", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "employee_ref", "label": "Employee", "unit": "", "target": "baseline", "placeholder": "Name or employee ID"}), "action_type": None, "next_nodes_json": json.dumps({"default": "SAL_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "SAL_1.2", "parent_node_id": "SAL_1.1", "category": "salary", "bot_prompt": "Current salary band / grade", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "current_band", "label": "Current Band", "unit": "", "target": "baseline", "placeholder": "e.g., Grade 5, Band C"}), "action_type": None, "next_nodes_json": json.dumps({"default": "SAL_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "SAL_1.3", "parent_node_id": "SAL_1.2", "category": "salary", "bot_prompt": "Provide justification or context", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "justification", "label": "Justification", "unit": "", "target": "baseline", "placeholder": "Reason for review / request"}), "action_type": None, "next_nodes_json": json.dumps({"default": "SAL_2.0"}), "is_active": True, "display_order": 4},
    {"node_id": "SAL_2.0", "parent_node_id": "SAL_1.3", "category": "salary", "bot_prompt": "Processing salary/benefits request...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "submit_request", "next_nodes_json": None, "is_active": True, "display_order": 5},

    # ========== FLEXIBLE WORKING ==========
    {"node_id": "FLX_1.0", "parent_node_id": "ROOT", "category": "flexible_working", "bot_prompt": "Type of flexible working arrangement?", "node_type": "option_select", "options_json": json.dumps(["Hybrid Working (Office + Home)", "Fully Remote", "Compressed Hours", "Part-Time Request", "Job Share", "Flexi-Time", "Term-Time Only"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "FLX_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "FLX_1.1", "parent_node_id": "FLX_1.0", "category": "flexible_working", "bot_prompt": "Proposed working pattern (e.g., Mon-Wed office, Thu-Fri home)", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "pattern", "label": "Proposed Pattern", "unit": "", "target": "baseline", "placeholder": "Describe your proposed arrangement"}), "action_type": None, "next_nodes_json": json.dumps({"default": "FLX_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "FLX_1.2", "parent_node_id": "FLX_1.1", "category": "flexible_working", "bot_prompt": "Proposed start date for the arrangement", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "start_date", "label": "Start Date", "unit": "", "target": "baseline", "placeholder": "DD/MM/YYYY"}), "action_type": None, "next_nodes_json": json.dumps({"default": "FLX_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "FLX_1.3", "parent_node_id": "FLX_1.2", "category": "flexible_working", "bot_prompt": "How will this arrangement impact your role and team?", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "impact_statement", "label": "Impact Assessment", "unit": "", "target": "baseline", "placeholder": "Explain how work will be covered"}), "action_type": None, "next_nodes_json": json.dumps({"default": "FLX_2.0"}), "is_active": True, "display_order": 4},
    {"node_id": "FLX_2.0", "parent_node_id": "FLX_1.3", "category": "flexible_working", "bot_prompt": "Submitting flexible working request (statutory right under Employment Rights Act 1996 s.80F)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "submit_request", "next_nodes_json": None, "is_active": True, "display_order": 5},

    # ========== GRIEVANCE ==========
    {"node_id": "GRV_1.0", "parent_node_id": "ROOT", "category": "grievance", "bot_prompt": "Nature of the grievance?", "node_type": "option_select", "options_json": json.dumps(["Bullying / Harassment", "Discrimination", "Unfair Treatment", "Working Conditions", "Pay Dispute", "Management Conduct", "Whistleblowing", "Other"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "GRV_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "GRV_1.1", "parent_node_id": "GRV_1.0", "category": "grievance", "bot_prompt": "Have you attempted to resolve this informally first?", "node_type": "option_select", "options_json": json.dumps(["Yes - informal resolution attempted", "No - I want to raise a formal grievance directly", "Not applicable - too serious for informal"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "GRV_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "GRV_1.2", "parent_node_id": "GRV_1.1", "category": "grievance", "bot_prompt": "Describe the grievance in detail (dates, people involved, what happened)", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "description", "label": "Description", "unit": "", "target": "baseline", "placeholder": "Provide full details..."}), "action_type": None, "next_nodes_json": json.dumps({"default": "GRV_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "GRV_1.3", "parent_node_id": "GRV_1.2", "category": "grievance", "bot_prompt": "What outcome are you seeking?", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "desired_outcome", "label": "Desired Outcome", "unit": "", "target": "baseline", "placeholder": "e.g., investigation, mediation, apology"}), "action_type": None, "next_nodes_json": json.dumps({"default": "GRV_2.0"}), "is_active": True, "display_order": 4},
    {"node_id": "GRV_2.0", "parent_node_id": "GRV_1.3", "category": "grievance", "bot_prompt": "Filing formal grievance (ACAS Code of Practice applies)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "escalate", "next_nodes_json": None, "is_active": True, "display_order": 5},

    # ========== DISCIPLINARY ==========
    {"node_id": "DIS_1.0", "parent_node_id": "ROOT", "category": "disciplinary", "bot_prompt": "Stage of disciplinary process?", "node_type": "option_select", "options_json": json.dumps(["Investigation Required", "Informal Warning", "First Written Warning", "Final Written Warning", "Dismissal Consideration", "Appeal"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "DIS_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "DIS_1.1", "parent_node_id": "DIS_1.0", "category": "disciplinary", "bot_prompt": "Nature of the misconduct or performance issue", "node_type": "option_select", "options_json": json.dumps(["Gross Misconduct", "Misconduct", "Capability / Performance", "Attendance", "Breach of Policy"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "DIS_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "DIS_1.2", "parent_node_id": "DIS_1.1", "category": "disciplinary", "bot_prompt": "Employee name and details of the issue", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "description", "label": "Details", "unit": "", "target": "baseline", "placeholder": "Employee name, dates, specifics of the issue"}), "action_type": None, "next_nodes_json": json.dumps({"default": "DIS_2.0"}), "is_active": True, "display_order": 3},
    {"node_id": "DIS_2.0", "parent_node_id": "DIS_1.2", "category": "disciplinary", "bot_prompt": "Processing disciplinary action (ACAS Code of Practice on Disciplinary Procedures applies)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "escalate", "next_nodes_json": None, "is_active": True, "display_order": 4},

    # ========== PERFORMANCE IMPROVEMENT PLAN ==========
    {"node_id": "PIP_1.0", "parent_node_id": "ROOT", "category": "performance", "bot_prompt": "PIP stage?", "node_type": "option_select", "options_json": json.dumps(["Initiate New PIP", "Review Existing PIP Progress", "Extend PIP Duration", "Close PIP (Successful)", "Close PIP (Unsuccessful - escalate)"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "PIP_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "PIP_1.1", "parent_node_id": "PIP_1.0", "category": "performance", "bot_prompt": "Employee name", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "employee_name", "label": "Employee", "unit": "", "target": "baseline", "placeholder": "Full name"}), "action_type": None, "next_nodes_json": json.dumps({"default": "PIP_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "PIP_1.2", "parent_node_id": "PIP_1.1", "category": "performance", "bot_prompt": "Areas of underperformance", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "areas", "label": "Performance Areas", "unit": "", "target": "baseline", "placeholder": "List specific areas needing improvement"}), "action_type": None, "next_nodes_json": json.dumps({"default": "PIP_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "PIP_1.3", "parent_node_id": "PIP_1.2", "category": "performance", "bot_prompt": "PIP duration", "node_type": "option_select", "options_json": json.dumps(["30 days", "60 days", "90 days"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "PIP_2.0"}), "is_active": True, "display_order": 4},
    {"node_id": "PIP_2.0", "parent_node_id": "PIP_1.3", "category": "performance", "bot_prompt": "Creating Performance Improvement Plan...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_ticket", "next_nodes_json": None, "is_active": True, "display_order": 5},

    # ========== REDUNDANCY ==========
    {"node_id": "RED_1.0", "parent_node_id": "ROOT", "category": "redundancy", "bot_prompt": "Redundancy stage?", "node_type": "option_select", "options_json": json.dumps(["Business Case / Justification", "Selection Criteria", "Consultation (Individual)", "Consultation (Collective 20+)", "Notice & Payment Calculation", "Appeal Process"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "RED_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "RED_1.1", "parent_node_id": "RED_1.0", "category": "redundancy", "bot_prompt": "Number of employees potentially affected", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "headcount", "label": "Headcount", "unit": "people", "target": "baseline", "min": 1, "max": 5000}), "action_type": None, "next_nodes_json": json.dumps({"default": "RED_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "RED_1.2", "parent_node_id": "RED_1.1", "category": "redundancy", "bot_prompt": "Reason for redundancy", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "reason", "label": "Business Reason", "unit": "", "target": "baseline", "placeholder": "e.g., restructure, site closure, reduced demand"}), "action_type": None, "next_nodes_json": json.dumps({"default": "RED_2.0"}), "is_active": True, "display_order": 3},
    {"node_id": "RED_2.0", "parent_node_id": "RED_1.2", "category": "redundancy", "bot_prompt": "Processing redundancy guidance (Employment Rights Act 1996, TULRCA 1992 applies for 20+ roles)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "lookup_policy", "next_nodes_json": None, "is_active": True, "display_order": 4},

    # ========== RESIGNATION & OFFBOARDING ==========
    {"node_id": "RES_1.0", "parent_node_id": "ROOT", "category": "offboarding", "bot_prompt": "What stage?", "node_type": "option_select", "options_json": json.dumps(["Resignation Received", "Exit Interview", "Notice Period Management", "Final Pay Calculation", "IT Access Revocation", "Return of Property"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "RES_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "RES_1.1", "parent_node_id": "RES_1.0", "category": "offboarding", "bot_prompt": "Employee name", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "employee_name", "label": "Employee", "unit": "", "target": "baseline", "placeholder": "Full name"}), "action_type": None, "next_nodes_json": json.dumps({"default": "RES_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "RES_1.2", "parent_node_id": "RES_1.1", "category": "offboarding", "bot_prompt": "Last working day", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "last_day", "label": "Last Day", "unit": "", "target": "baseline", "placeholder": "DD/MM/YYYY"}), "action_type": None, "next_nodes_json": json.dumps({"default": "RES_2.0"}), "is_active": True, "display_order": 3},
    {"node_id": "RES_2.0", "parent_node_id": "RES_1.2", "category": "offboarding", "bot_prompt": "Generating offboarding checklist...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_ticket", "next_nodes_json": None, "is_active": True, "display_order": 4},

    # ========== POLICY QUESTION ==========
    {"node_id": "POL_1.0", "parent_node_id": "ROOT", "category": "policy", "bot_prompt": "Which policy area?", "node_type": "option_select", "options_json": json.dumps(["Working Hours & Overtime", "Dress Code", "Social Media Policy", "Data Protection (GDPR)", "Whistleblowing", "Equal Opportunities", "Anti-Bribery", "Health Surveillance", "Company Vehicle Policy", "Expenses Policy"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "POL_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "POL_1.1", "parent_node_id": "POL_1.0", "category": "policy", "bot_prompt": "What specific question do you have about this policy?", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "question", "label": "Your Question", "unit": "", "target": "baseline", "placeholder": "Type your specific policy question"}), "action_type": None, "next_nodes_json": json.dumps({"default": "POL_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "POL_2.0", "parent_node_id": "POL_1.1", "category": "policy", "bot_prompt": "Looking up policy and searching for latest guidance...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "lookup_policy", "next_nodes_json": None, "is_active": True, "display_order": 3},
]


def get_seed_sql() -> str:
    """Generate SQL INSERT statements for HR tree nodes."""
    table = TABLE_HR_TREES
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
    print(f"HR tree: {len(NODES)} nodes")
    print(get_seed_sql()[:500])
