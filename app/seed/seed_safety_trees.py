"""Seed comprehensive Health & Safety decision tree nodes."""
from __future__ import annotations

import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_here))

from config import CATALOG, SCHEMA, TABLE_SAFETY_TREES

NODES = [
    # ========== ROOT ==========
    {
        "node_id": "ROOT",
        "parent_node_id": None,
        "category": "all",
        "bot_prompt": "What health & safety matter do you need help with?",
        "node_type": "root",
        "options_json": json.dumps([
            "Incident / Accident Report",
            "Near-Miss Report",
            "Risk Assessment",
            "COSHH Assessment",
            "Fire Risk Assessment",
            "Manual Handling Assessment",
            "Working at Height",
            "Noise Assessment",
            "Contractor Safety",
            "PPE Compliance Check",
            "LOLER / PUWER Inspection",
            "Safety Policy Question",
        ]),
        "value_config_json": None,
        "action_type": None,
        "next_nodes_json": json.dumps({
            "Incident / Accident Report": "INC_1.0",
            "Near-Miss Report": "NM_1.0",
            "Risk Assessment": "RA_1.0",
            "COSHH Assessment": "COSHH_1.0",
            "Fire Risk Assessment": "FRA_1.0",
            "Manual Handling Assessment": "MH_1.0",
            "Working at Height": "WAH_1.0",
            "Noise Assessment": "NOI_1.0",
            "Contractor Safety": "CON_1.0",
            "PPE Compliance Check": "PPE_1.0",
            "LOLER / PUWER Inspection": "LPI_1.0",
            "Safety Policy Question": "SPQ_1.0",
        }),
        "is_active": True,
        "display_order": 0,
    },

    # ========== INCIDENT REPORT ==========
    {"node_id": "INC_1.0", "parent_node_id": "ROOT", "category": "incident", "bot_prompt": "Incident severity?", "node_type": "option_select", "options_json": json.dumps(["RIDDOR Reportable (Major Injury / >7 days)", "Lost Time Injury", "First Aid Only", "Property Damage Only", "Environmental Release"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "INC_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "INC_1.1", "parent_node_id": "INC_1.0", "category": "incident", "bot_prompt": "Date and time of incident", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "incident_datetime", "label": "Date/Time", "unit": "", "target": "baseline", "placeholder": "DD/MM/YYYY HH:MM"}), "action_type": None, "next_nodes_json": json.dumps({"default": "INC_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "INC_1.2", "parent_node_id": "INC_1.1", "category": "incident", "bot_prompt": "Location of incident", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "location", "label": "Location", "unit": "", "target": "baseline", "placeholder": "e.g., Workshop Bay 3, Car Park, Lab 2"}), "action_type": None, "next_nodes_json": json.dumps({"default": "INC_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "INC_1.3", "parent_node_id": "INC_1.2", "category": "incident", "bot_prompt": "Name of injured person (or 'N/A' if property only)", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "injured_person", "label": "Person", "unit": "", "target": "baseline", "placeholder": "Full name or N/A"}), "action_type": None, "next_nodes_json": json.dumps({"default": "INC_1.4"}), "is_active": True, "display_order": 4},
    {"node_id": "INC_1.4", "parent_node_id": "INC_1.3", "category": "incident", "bot_prompt": "Description of what happened", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "description", "label": "Description", "unit": "", "target": "baseline", "placeholder": "What happened, what was the person doing, what went wrong"}), "action_type": None, "next_nodes_json": json.dumps({"default": "INC_1.5"}), "is_active": True, "display_order": 5},
    {"node_id": "INC_1.5", "parent_node_id": "INC_1.4", "category": "incident", "bot_prompt": "Immediate actions taken", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "immediate_actions", "label": "Actions Taken", "unit": "", "target": "baseline", "placeholder": "First aid given, area cordoned off, etc."}), "action_type": None, "next_nodes_json": json.dumps({"default": "INC_2.0"}), "is_active": True, "display_order": 6},
    {"node_id": "INC_2.0", "parent_node_id": "INC_1.5", "category": "incident", "bot_prompt": "Filing incident report (RIDDOR notification will be triggered if applicable)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "file_incident", "next_nodes_json": None, "is_active": True, "display_order": 7},

    # ========== NEAR-MISS ==========
    {"node_id": "NM_1.0", "parent_node_id": "ROOT", "category": "near_miss", "bot_prompt": "What type of near-miss?", "node_type": "option_select", "options_json": json.dumps(["Slip / Trip / Fall (prevented)", "Falling Object", "Moving Vehicle", "Equipment Malfunction", "Chemical Spill (contained)", "Electrical", "Structural / Building", "Other"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "NM_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "NM_1.1", "parent_node_id": "NM_1.0", "category": "near_miss", "bot_prompt": "Location and date", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "location_date", "label": "Location & Date", "unit": "", "target": "baseline", "placeholder": "e.g., Workshop entrance, 28/05/2026"}), "action_type": None, "next_nodes_json": json.dumps({"default": "NM_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "NM_1.2", "parent_node_id": "NM_1.1", "category": "near_miss", "bot_prompt": "What happened and what could have happened?", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "description", "label": "Description", "unit": "", "target": "baseline", "placeholder": "Describe the near-miss and potential consequences"}), "action_type": None, "next_nodes_json": json.dumps({"default": "NM_2.0"}), "is_active": True, "display_order": 3},
    {"node_id": "NM_2.0", "parent_node_id": "NM_1.2", "category": "near_miss", "bot_prompt": "Filing near-miss report...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "file_incident", "next_nodes_json": None, "is_active": True, "display_order": 4},

    # ========== RISK ASSESSMENT ==========
    {"node_id": "RA_1.0", "parent_node_id": "ROOT", "category": "risk_assessment", "bot_prompt": "Risk assessment type?", "node_type": "option_select", "options_json": json.dumps(["General Workplace", "Task-Specific", "New Process / Equipment", "Young Person", "Lone Working", "Display Screen Equipment (DSE)", "Pregnant Worker"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "RA_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "RA_1.1", "parent_node_id": "RA_1.0", "category": "risk_assessment", "bot_prompt": "Activity / area being assessed", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "activity", "label": "Activity/Area", "unit": "", "target": "baseline", "placeholder": "e.g., CNC machining, warehouse forklift operations"}), "action_type": None, "next_nodes_json": json.dumps({"default": "RA_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "RA_1.2", "parent_node_id": "RA_1.1", "category": "risk_assessment", "bot_prompt": "Hazards identified", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "hazards", "label": "Hazards", "unit": "", "target": "baseline", "placeholder": "List the hazards (e.g., rotating machinery, hot surfaces, chemicals)"}), "action_type": None, "next_nodes_json": json.dumps({"default": "RA_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "RA_1.3", "parent_node_id": "RA_1.2", "category": "risk_assessment", "bot_prompt": "Who might be harmed?", "node_type": "option_select", "options_json": json.dumps(["Employees", "Contractors", "Visitors", "Members of Public", "Young Persons", "Pregnant Workers", "Multiple Groups"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "RA_2.0"}), "is_active": True, "display_order": 4},
    {"node_id": "RA_2.0", "parent_node_id": "RA_1.3", "category": "risk_assessment", "bot_prompt": "Generating risk matrix and control measures (Management of H&S at Work Regs 1999)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_risk_matrix", "next_nodes_json": None, "is_active": True, "display_order": 5},

    # ========== COSHH ==========
    {"node_id": "COSHH_1.0", "parent_node_id": "ROOT", "category": "coshh", "bot_prompt": "COSHH assessment purpose?", "node_type": "option_select", "options_json": json.dumps(["New Substance Introduction", "Existing Assessment Review", "Substitution Assessment", "Exposure Monitoring", "Health Surveillance Trigger"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "COSHH_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "COSHH_1.1", "parent_node_id": "COSHH_1.0", "category": "coshh", "bot_prompt": "Substance name and product code", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "substance", "label": "Substance", "unit": "", "target": "baseline", "placeholder": "e.g., Isopropanol (IPA), Araldite 2015"}), "action_type": None, "next_nodes_json": json.dumps({"default": "COSHH_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "COSHH_1.2", "parent_node_id": "COSHH_1.1", "category": "coshh", "bot_prompt": "GHS hazard classification (from Safety Data Sheet)", "node_type": "option_select", "options_json": json.dumps(["Flammable", "Toxic / Acute Toxicity", "Corrosive", "Irritant / Sensitiser", "Carcinogenic / Mutagenic / Reprotoxic (CMR)", "Environmental Hazard", "Multiple Hazards", "Unknown - need SDS review"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "COSHH_1.3"}), "is_active": True, "display_order": 3},
    {"node_id": "COSHH_1.3", "parent_node_id": "COSHH_1.2", "category": "coshh", "bot_prompt": "How is the substance used? (task, quantity, frequency)", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "usage", "label": "Usage", "unit": "", "target": "baseline", "placeholder": "e.g., Cleaning PCBs, 500ml daily, in fume cupboard"}), "action_type": None, "next_nodes_json": json.dumps({"default": "COSHH_2.0"}), "is_active": True, "display_order": 4},
    {"node_id": "COSHH_2.0", "parent_node_id": "COSHH_1.3", "category": "coshh", "bot_prompt": "Generating COSHH assessment (COSHH Regulations 2002 apply)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_coshh", "next_nodes_json": None, "is_active": True, "display_order": 5},

    # ========== FIRE RISK ASSESSMENT ==========
    {"node_id": "FRA_1.0", "parent_node_id": "ROOT", "category": "fire_risk", "bot_prompt": "Fire risk assessment scope?", "node_type": "option_select", "options_json": json.dumps(["Whole Building / Premises", "Specific Area / Department", "New Process / Activity", "Post-Incident Review", "Annual Review"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "FRA_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "FRA_1.1", "parent_node_id": "FRA_1.0", "category": "fire_risk", "bot_prompt": "Building / area name", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "building", "label": "Building/Area", "unit": "", "target": "baseline", "placeholder": "e.g., Main Lab Block A, Warehouse Unit 3"}), "action_type": None, "next_nodes_json": json.dumps({"default": "FRA_1.2"}), "is_active": True, "display_order": 2},
    {"node_id": "FRA_1.2", "parent_node_id": "FRA_1.1", "category": "fire_risk", "bot_prompt": "Maximum occupancy and vulnerable persons?", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "occupancy", "label": "Occupancy", "unit": "persons", "target": "baseline", "placeholder": "e.g., 45 staff, 3 disabled, visitors"}), "action_type": None, "next_nodes_json": json.dumps({"default": "FRA_2.0"}), "is_active": True, "display_order": 3},
    {"node_id": "FRA_2.0", "parent_node_id": "FRA_1.2", "category": "fire_risk", "bot_prompt": "Generating fire risk assessment (Regulatory Reform (Fire Safety) Order 2005)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_risk_matrix", "next_nodes_json": None, "is_active": True, "display_order": 4},

    # ========== MANUAL HANDLING ==========
    {"node_id": "MH_1.0", "parent_node_id": "ROOT", "category": "manual_handling", "bot_prompt": "Type of manual handling?", "node_type": "option_select", "options_json": json.dumps(["Lifting", "Carrying", "Pushing / Pulling", "Repetitive Tasks", "Awkward Postures"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "MH_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "MH_1.1", "parent_node_id": "MH_1.0", "category": "manual_handling", "bot_prompt": "Describe the task and load weight", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "task", "label": "Task & Weight", "unit": "", "target": "baseline", "placeholder": "e.g., Lifting 25kg boxes from floor to shelf (1.5m), 20 times/shift"}), "action_type": None, "next_nodes_json": json.dumps({"default": "MH_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "MH_2.0", "parent_node_id": "MH_1.1", "category": "manual_handling", "bot_prompt": "Generating manual handling assessment (Manual Handling Operations Regs 1992)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_risk_matrix", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== WORKING AT HEIGHT ==========
    {"node_id": "WAH_1.0", "parent_node_id": "ROOT", "category": "working_at_height", "bot_prompt": "Working at height activity?", "node_type": "option_select", "options_json": json.dumps(["Ladder Use", "Scaffold", "Mobile Elevated Work Platform (MEWP)", "Roofwork", "Fragile Surfaces", "Fall Arrest System"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "WAH_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "WAH_1.1", "parent_node_id": "WAH_1.0", "category": "working_at_height", "bot_prompt": "Working height and duration", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "height_duration", "label": "Height & Duration", "unit": "", "target": "baseline", "placeholder": "e.g., 4m for 2 hours, gutter cleaning"}), "action_type": None, "next_nodes_json": json.dumps({"default": "WAH_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "WAH_2.0", "parent_node_id": "WAH_1.1", "category": "working_at_height", "bot_prompt": "Assessing work at height controls (Work at Height Regulations 2005)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_risk_matrix", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== NOISE ==========
    {"node_id": "NOI_1.0", "parent_node_id": "ROOT", "category": "noise", "bot_prompt": "Noise assessment purpose?", "node_type": "option_select", "options_json": json.dumps(["New Process / Machine", "Routine Monitoring", "Employee Complaint", "Regulatory Compliance Check"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "NOI_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "NOI_1.1", "parent_node_id": "NOI_1.0", "category": "noise", "bot_prompt": "Area / equipment and estimated noise level (if known)", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "noise_source", "label": "Source & Level", "unit": "", "target": "baseline", "placeholder": "e.g., CNC shop floor, estimated 85-90 dB(A)"}), "action_type": None, "next_nodes_json": json.dumps({"default": "NOI_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "NOI_2.0", "parent_node_id": "NOI_1.1", "category": "noise", "bot_prompt": "Processing noise assessment (Control of Noise at Work Regs 2005)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_risk_matrix", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== CONTRACTOR SAFETY ==========
    {"node_id": "CON_1.0", "parent_node_id": "ROOT", "category": "contractor", "bot_prompt": "Contractor safety matter?", "node_type": "option_select", "options_json": json.dumps(["Pre-Qualification Assessment", "Site Induction Required", "Permit to Work", "Method Statement Review", "CDM Principal Contractor Duties", "Contractor Incident"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "CON_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "CON_1.1", "parent_node_id": "CON_1.0", "category": "contractor", "bot_prompt": "Contractor company name and work description", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "contractor", "label": "Contractor & Work", "unit": "", "target": "baseline", "placeholder": "e.g., ABC Electrical - rewiring Lab 2"}), "action_type": None, "next_nodes_json": json.dumps({"default": "CON_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "CON_2.0", "parent_node_id": "CON_1.1", "category": "contractor", "bot_prompt": "Processing contractor safety requirements (CDM Regulations 2015 if applicable)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_risk_matrix", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== PPE ==========
    {"node_id": "PPE_1.0", "parent_node_id": "ROOT", "category": "ppe", "bot_prompt": "PPE compliance check type?", "node_type": "option_select", "options_json": json.dumps(["PPE Selection for Task", "PPE Inspection Due", "PPE Training Record", "PPE Issue / Replacement", "PPE Adequacy Review"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "PPE_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "PPE_1.1", "parent_node_id": "PPE_1.0", "category": "ppe", "bot_prompt": "Task or area requiring PPE", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "task", "label": "Task/Area", "unit": "", "target": "baseline", "placeholder": "e.g., Grinding in workshop, chemical mixing"}), "action_type": None, "next_nodes_json": json.dumps({"default": "PPE_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "PPE_2.0", "parent_node_id": "PPE_1.1", "category": "ppe", "bot_prompt": "Checking PPE requirements (PPE at Work Regs 1992)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "check_ppe", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== LOLER / PUWER ==========
    {"node_id": "LPI_1.0", "parent_node_id": "ROOT", "category": "loler_puwer", "bot_prompt": "Which regulation?", "node_type": "option_select", "options_json": json.dumps(["LOLER (Lifting Operations)", "PUWER (Work Equipment)", "Both"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "LPI_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "LPI_1.1", "parent_node_id": "LPI_1.0", "category": "loler_puwer", "bot_prompt": "Equipment identification and last inspection date", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "equipment", "label": "Equipment", "unit": "", "target": "baseline", "placeholder": "e.g., Overhead crane Bay 2, last inspected 01/02/2026"}), "action_type": None, "next_nodes_json": json.dumps({"default": "LPI_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "LPI_2.0", "parent_node_id": "LPI_1.1", "category": "loler_puwer", "bot_prompt": "Checking inspection compliance (LOLER 1998 / PUWER 1998)...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "check_ppe", "next_nodes_json": None, "is_active": True, "display_order": 3},

    # ========== POLICY QUESTION ==========
    {"node_id": "SPQ_1.0", "parent_node_id": "ROOT", "category": "policy", "bot_prompt": "Safety policy topic?", "node_type": "option_select", "options_json": json.dumps(["Smoking / Vaping Policy", "Drug & Alcohol Policy", "Lone Working", "Violence & Aggression", "Driving for Work", "First Aid Provision", "Emergency Procedures", "Asbestos Management", "Legionella", "DSEAR (Explosive Atmospheres)"]), "value_config_json": None, "action_type": None, "next_nodes_json": json.dumps({"default": "SPQ_1.1"}), "is_active": True, "display_order": 1},
    {"node_id": "SPQ_1.1", "parent_node_id": "SPQ_1.0", "category": "policy", "bot_prompt": "What specific question do you have?", "node_type": "value_entry", "options_json": None, "value_config_json": json.dumps({"param": "question", "label": "Question", "unit": "", "target": "baseline", "placeholder": "Type your safety policy question"}), "action_type": None, "next_nodes_json": json.dumps({"default": "SPQ_2.0"}), "is_active": True, "display_order": 2},
    {"node_id": "SPQ_2.0", "parent_node_id": "SPQ_1.1", "category": "policy", "bot_prompt": "Searching HSE guidance and regulations...", "node_type": "action", "options_json": None, "value_config_json": None, "action_type": "generate_risk_matrix", "next_nodes_json": None, "is_active": True, "display_order": 3},
]


def get_seed_sql() -> str:
    table = TABLE_SAFETY_TREES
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
    print(f"Safety tree: {len(NODES)} nodes")
