"""Decision Tree Engine - loads tree from UC, traverses nodes, validates values.

Supports multiple domains with separate UC tables per domain.
"""
from __future__ import annotations

import json
import logging
import re
import uuid
from typing import Any, Optional

from app.config import TABLE_DECISION_TREES, TABLE_HR_TREES, TABLE_QUALITY_TREES, TABLE_SAFETY_TREES
from app.seed.seed_decision_trees import NODES as FALLBACK_FIRE_NODES

logger = logging.getLogger(__name__)

# Table mapping by domain
DOMAIN_TABLES = {
    "fire": TABLE_DECISION_TREES,
    "hr": TABLE_HR_TREES,
    "quality": TABLE_QUALITY_TREES,
    "safety": TABLE_SAFETY_TREES,
}

# Per-domain tree cache: domain -> {node_id -> node}
_tree_cache: dict[str, dict[str, dict]] = {}

# Active tree sessions
_tree_sessions: dict[str, dict[str, Any]] = {}


def _get_fallback_nodes(domain: str) -> list[dict]:
    """Get fallback nodes for a domain when UC is unavailable."""
    if domain == "fire":
        return FALLBACK_FIRE_NODES
    elif domain == "hr":
        from app.seed.seed_hr_trees import NODES
        return NODES
    elif domain == "quality":
        from app.seed.seed_quality_trees import NODES
        return NODES
    elif domain == "safety":
        from app.seed.seed_safety_trees import NODES
        return NODES
    return FALLBACK_FIRE_NODES


def _load_tree(domain: str = "fire") -> dict[str, dict]:
    """Load all tree nodes from UC (or fallback) for a specific domain."""
    global _tree_cache
    if domain in _tree_cache and _tree_cache[domain]:
        return _tree_cache[domain]

    table = DOMAIN_TABLES.get(domain, TABLE_DECISION_TREES)
    nodes = []

    try:
        from app.repositories.uc_repository import execute_sql
        rows = execute_sql(f"SELECT * FROM {table} WHERE is_active = true ORDER BY display_order")
        if rows:
            nodes = rows
    except Exception as e:
        logger.warning("Failed to load %s tree from UC (%s), using fallback: %s", domain, table, e)

    if not nodes:
        nodes = _get_fallback_nodes(domain)

    domain_cache: dict[str, dict] = {}
    for node in nodes:
        nid = node.get("node_id", "")
        domain_cache[nid] = node

    _tree_cache[domain] = domain_cache
    logger.info("Loaded %d decision tree nodes for domain '%s'", len(domain_cache), domain)
    return domain_cache


def invalidate_cache(domain: Optional[str] = None) -> None:
    """Clear tree cache. If domain specified, clear only that domain."""
    global _tree_cache
    if domain:
        _tree_cache.pop(domain, None)
    else:
        _tree_cache = {}


def get_node(node_id: str, domain: str = "fire") -> Optional[dict]:
    """Get a specific node by ID."""
    tree = _load_tree(domain)
    return tree.get(node_id)


def start_tree_session(domain: str = "fire", category: Optional[str] = None) -> dict[str, Any]:
    """Start a new tree-driven conversation session for a given domain.

    Returns the initial node (ROOT or category root) and session metadata.
    """
    session_id = str(uuid.uuid4())
    tree = _load_tree(domain)

    if category:
        start_node_id = None
        for nid, node in tree.items():
            if node.get("category") == category and node.get("parent_node_id") == "ROOT":
                start_node_id = nid
                break
        if not start_node_id:
            start_node_id = "ROOT"
    else:
        start_node_id = "ROOT"

    start_node = tree.get(start_node_id, tree.get("ROOT"))

    session = {
        "session_id": session_id,
        "domain": domain,
        "current_node_id": start_node_id,
        "path": [start_node_id],
        "collected_values": {"baseline": {}, "proposed": {}},
        "options_selected": {},
        "is_complete": False,
        "category": category,
    }
    _tree_sessions[session_id] = session

    return {
        "session_id": session_id,
        "domain": domain,
        "current_node": _format_node_response(start_node),
        "progress": _build_progress(session),
    }


def respond_to_node(session_id: str, user_input: str) -> dict[str, Any]:
    """Process a user response to the current tree node and advance to next.

    Args:
        session_id: Active tree session ID.
        user_input: User's response (option selection or value entry).

    Returns:
        Next node info, collected state, and progress.
    """
    session = _tree_sessions.get(session_id)
    if not session:
        return {"error": "Session not found", "session_id": session_id}

    domain = session.get("domain", "fire")
    tree = _load_tree(domain)
    current_node = tree.get(session["current_node_id"])
    if not current_node:
        return {"error": "Current node not found"}

    node_type = current_node.get("node_type", "")

    if node_type == "option_select":
        _process_option_select(session, current_node, user_input)
    elif node_type == "value_entry":
        validated = _validate_value_entry(current_node, user_input)
        if validated.get("error"):
            return {
                "session_id": session_id,
                "domain": domain,
                "current_node": _format_node_response(current_node),
                "validation_error": validated["error"],
                "progress": _build_progress(session),
            }
        _store_value(session, current_node, validated["value"])
    elif node_type == "root":
        _process_option_select(session, current_node, user_input)

    next_node_id = _get_next_node_id(current_node, user_input)

    if not next_node_id:
        session["is_complete"] = True
        return {
            "session_id": session_id,
            "domain": domain,
            "current_node": None,
            "is_complete": True,
            "collected_values": session["collected_values"],
            "progress": _build_progress(session),
        }

    next_node = tree.get(next_node_id)
    if not next_node:
        session["is_complete"] = True
        return {
            "session_id": session_id,
            "domain": domain,
            "current_node": None,
            "is_complete": True,
            "collected_values": session["collected_values"],
            "progress": _build_progress(session),
        }

    session["current_node_id"] = next_node_id
    session["path"].append(next_node_id)

    if next_node.get("node_type") == "action":
        action_result = _execute_action(session, next_node)
        session["is_complete"] = True
        # Bridge assessment result into the session service for report generation
        if action_result and action_result.get("action") == "assessment_complete":
            _persist_assessment_to_session(session_id, session, action_result)
        return {
            "session_id": session_id,
            "domain": domain,
            "current_node": _format_node_response(next_node),
            "is_complete": True,
            "action_result": action_result,
            "collected_values": session["collected_values"],
            "progress": _build_progress(session),
        }

    return {
        "session_id": session_id,
        "domain": domain,
        "current_node": _format_node_response(next_node),
        "is_complete": False,
        "collected_values": session["collected_values"],
        "progress": _build_progress(session),
    }


def _persist_assessment_to_session(tree_session_id: str, session: dict, action_result: dict) -> None:
    """Bridge tree assessment results into session_service so report generation works."""
    try:
        from app.services.session_service import get_or_create_session, _sessions
        from app.models.schemas import (
            DoorBaseline, DoorProposed, ParameterVerdict, Verdict,
            IntumescentSeal, SessionState
        )

        collected = session.get("collected_values", {})
        baseline_data = collected.get("baseline", {})
        proposed_data = collected.get("proposed", {})

        # Get or create the main session using the tree session ID
        main_session = get_or_create_session(tree_session_id)

        # Build intumescent seal if available
        seal_data = baseline_data.get("intumescent_seal")
        seal = None
        if seal_data and isinstance(seal_data, dict):
            seal = IntumescentSeal(
                width_mm=seal_data.get("width_mm"),
                depth_mm=seal_data.get("depth_mm"),
            )

        # Populate baseline
        main_session.baseline = DoorBaseline(
            height_mm=baseline_data.get("height_mm"),
            width_mm=baseline_data.get("width_mm"),
            thickness_mm=baseline_data.get("thickness_mm"),
            fire_rating_minutes=baseline_data.get("fire_rating_minutes"),
            leaf_count=baseline_data.get("leaf_count"),
            core_material=baseline_data.get("core_material"),
            manufacturer=baseline_data.get("manufacturer"),
            intumescent_seal=seal,
        )

        # Populate proposed
        main_session.proposed = DoorProposed(
            height_mm=proposed_data.get("height_mm"),
            width_mm=proposed_data.get("width_mm"),
            thickness_mm=proposed_data.get("thickness_mm"),
            modification_description=proposed_data.get("modification_description"),
        )

        # Populate verdicts
        verdicts_raw = action_result.get("verdicts", [])
        main_session.verdicts = []
        for v in verdicts_raw:
            if isinstance(v, dict):
                verdict_str = v.get("verdict", "INSUFFICIENT_EVIDENCE")
                try:
                    verdict_enum = Verdict(verdict_str)
                except ValueError:
                    verdict_enum = Verdict.INSUFFICIENT_EVIDENCE
                main_session.verdicts.append(ParameterVerdict(
                    parameter=v.get("parameter", ""),
                    verdict=verdict_enum,
                    rule_refs=v.get("rule_refs", [v.get("rule_reference", "")]),
                    explanation=v.get("explanation", ""),
                ))

        # If no verdicts but we have an overall verdict, create a summary verdict
        overall_str = action_result.get("overall_verdict", "INSUFFICIENT_EVIDENCE")
        try:
            main_session.overall_verdict = Verdict(overall_str)
        except ValueError:
            main_session.overall_verdict = Verdict.INSUFFICIENT_EVIDENCE

        # Even with no detailed verdicts, create a generic one so report can be generated
        if not main_session.verdicts:
            main_session.verdicts = [ParameterVerdict(
                parameter="Overall Assessment",
                verdict=main_session.overall_verdict,
                rule_refs=["EXAP Extended Application Rules"],
                explanation=action_result.get("explanation", f"Assessment completed with verdict: {overall_str}. Proposed modification from baseline {baseline_data.get('height_mm','?')}mm H x {baseline_data.get('width_mm','?')}mm W to {proposed_data.get('height_mm','?')}mm H."),
            )]

        main_session.comparison = action_result.get("comparison")

        # Ensure it's in the sessions dict
        _sessions[tree_session_id] = main_session
        logger.info("Persisted tree assessment to session service: %s", tree_session_id)
    except Exception as e:
        logger.warning("Failed to persist tree assessment to session: %s", e)
        import traceback
        logger.warning(traceback.format_exc())


def get_tree_state(session_id: str) -> Optional[dict[str, Any]]:
    """Get current state of a tree session."""
    session = _tree_sessions.get(session_id)
    if not session:
        return None

    domain = session.get("domain", "fire")
    tree = _load_tree(domain)
    current_node = tree.get(session["current_node_id"])

    return {
        "session_id": session_id,
        "domain": domain,
        "current_node": _format_node_response(current_node) if current_node else None,
        "path": session["path"],
        "collected_values": session["collected_values"],
        "is_complete": session["is_complete"],
        "progress": _build_progress(session),
    }


def list_all_nodes(domain: str = "fire") -> list[dict]:
    """List all tree nodes for a domain (for debug/admin)."""
    tree = _load_tree(domain)
    return [_format_node_response(n) for n in tree.values()]


# ============================================================
# INTERNAL HELPERS
# ============================================================

def _format_node_response(node: dict) -> dict:
    """Format a tree node for API response."""
    options = None
    if node.get("options_json"):
        try:
            options = json.loads(node["options_json"]) if isinstance(node["options_json"], str) else node["options_json"]
        except (json.JSONDecodeError, TypeError):
            options = None

    value_config = None
    if node.get("value_config_json"):
        try:
            value_config = json.loads(node["value_config_json"]) if isinstance(node["value_config_json"], str) else node["value_config_json"]
        except (json.JSONDecodeError, TypeError):
            value_config = None

    return {
        "node_id": node.get("node_id"),
        "bot_prompt": node.get("bot_prompt"),
        "node_type": node.get("node_type"),
        "category": node.get("category"),
        "options": options,
        "value_config": value_config,
        "action_type": node.get("action_type"),
    }


def _process_option_select(session: dict, node: dict, user_input: str) -> None:
    """Record an option selection."""
    session["options_selected"][node["node_id"]] = user_input

    node_id = node.get("node_id", "")
    if "1.0" in node_id and "DOOR" in node_id:
        match = re.search(r"\d+", user_input)
        if match:
            session["collected_values"]["baseline"]["fire_rating_minutes"] = int(match.group())
    elif "1.1" in node_id and "DOOR" in node_id:
        if "single" in user_input.lower():
            session["collected_values"]["baseline"]["leaf_count"] = 1
        else:
            session["collected_values"]["baseline"]["leaf_count"] = 2
    elif "2.3" in node_id and "DOOR" in node_id:
        session["collected_values"]["baseline"]["core_material"] = user_input


def _validate_value_entry(node: dict, user_input: str) -> dict:
    """Validate a value entry using regex + range checks. LLM fallback for ambiguous."""
    config_raw = node.get("value_config_json", "{}")
    try:
        config = json.loads(config_raw) if isinstance(config_raw, str) else (config_raw or {})
    except (json.JSONDecodeError, TypeError):
        config = {}

    unit = config.get("unit", "")
    param = config.get("param", "")

    # For text-based params, accept as-is
    text_params = (
        "manufacturer", "modification_description", "proposed_dims", "duct_size",
        "aperture_size", "section_size",
        "employee_name", "start_date", "job_title", "notes",
        "leave_start", "leave_end", "description", "question",
        "defect_description", "containment_action", "audit_scope", "audit_date",
        "ncr_reference", "root_cause", "corrective_action", "clause",
        "location", "incident_time", "immediate_action", "activity",
        "hazards", "existing_controls", "substance", "usage", "controls",
        "area", "concerns",
    )
    if param in text_params:
        return {"value": user_input.strip()}

    if param == "intumescent_seal":
        if user_input.lower().strip() in ("none", "no", "n/a", "not applicable"):
            return {"value": None}
        seal_match = re.search(r"(\d+(?:\.\d+)?)\s*[xX×]\s*(\d+(?:\.\d+)?)", user_input)
        if seal_match:
            return {"value": {"width_mm": float(seal_match.group(1)), "depth_mm": float(seal_match.group(2))}}
        return {"error": "Please enter seal dimensions as width x depth (e.g., '15 x 4') or 'none'"}

    num_match = re.search(r"(\d+(?:\.\d+)?)", user_input)
    if not num_match:
        val = _llm_normalize_value(user_input, config)
        if val is not None:
            return {"value": val}
        return {"error": f"Please enter a numeric value{f' in {unit}' if unit else ''}"}

    value = float(num_match.group(1))

    if "meter" in user_input.lower() or user_input.strip().endswith("m") and not user_input.strip().endswith("mm"):
        value = value * 1000

    min_val = config.get("min")
    max_val = config.get("max")
    label = config.get("label", "Value")
    if min_val and value < min_val:
        return {"error": f"{label} of {value:.0f}{unit} seems too low. Expected range is {min_val}\u2013{max_val}{unit}. Did you mean something else?"}
    if max_val and value > max_val:
        return {"error": f"{label} of {value:.0f}{unit} exceeds the expected range ({min_val}\u2013{max_val}{unit}). Please double-check \u2014 did you add an extra digit?"}

    return {"value": value}


def _llm_normalize_value(text: str, config: dict) -> Optional[float]:
    """Use LLM to normalize ambiguous text to a number."""
    try:
        from app.services.llm_service import call_llm
        prompt = (
            f"Extract a single numeric value in {config.get('unit', 'mm')} from this text. "
            f"Return ONLY the number, nothing else. If you can't extract a number, return 'NONE'.\n"
            f"Text: {text}"
        )
        result = call_llm("You extract numeric values from text. Return only the number.", prompt)
        if result and result.strip() != "NONE":
            num = re.search(r"(\d+(?:\.\d+)?)", result)
            if num:
                return float(num.group(1))
    except Exception:
        pass
    return None


def _store_value(session: dict, node: dict, value: Any) -> None:
    """Store a validated value into the session's collected_values."""
    config_raw = node.get("value_config_json", "{}")
    try:
        config = json.loads(config_raw) if isinstance(config_raw, str) else (config_raw or {})
    except (json.JSONDecodeError, TypeError):
        config = {}

    param = config.get("param", "value")
    target = config.get("target", "baseline")

    if target not in session["collected_values"]:
        session["collected_values"][target] = {}

    session["collected_values"][target][param] = value


def _get_next_node_id(node: dict, user_input: str) -> Optional[str]:
    """Determine the next node ID based on current node and user input.
    Uses exact match -> case-insensitive -> keyword/substring -> LLM fallback.
    """
    next_raw = node.get("next_nodes_json")
    if not next_raw:
        return None

    try:
        next_map = json.loads(next_raw) if isinstance(next_raw, str) else next_raw
    except (json.JSONDecodeError, TypeError):
        return None

    if not isinstance(next_map, dict):
        return None

    # Exact match
    if user_input in next_map:
        return next_map[user_input]

    # Case-insensitive match
    input_lower = user_input.lower().strip()
    for key, val in next_map.items():
        if key.lower() == input_lower:
            return val

    # Keyword/substring match: check if user input contains key words
    non_default_keys = [k for k in next_map.keys() if k != "default"]
    if non_default_keys:
        best_match = None
        best_score = 0
        for key in non_default_keys:
            key_words = set(key.lower().split())
            input_words = set(input_lower.split())
            # Score by word overlap
            overlap = key_words & input_words
            score = len(overlap)
            # Also check if key is a substring of input or vice versa
            if key.lower() in input_lower:
                score += 5
            elif input_lower in key.lower():
                score += 3
            if score > best_score:
                best_score = score
                best_match = key

        if best_match and best_score >= 1:
            return next_map[best_match]

        # LLM fallback for ambiguous input
        try:
            from app.services.llm_service import call_llm
            options_str = ", ".join(non_default_keys)
            prompt = (
                f"The user said: \"{user_input}\"\n"
                f"Available options are: {options_str}\n"
                f"Which option best matches the user's intent? "
                f"Reply with ONLY the exact option text from the list, nothing else."
            )
            llm_choice = call_llm(prompt, system="You are a precise option matcher. Reply with only the matching option text.")
            if llm_choice:
                choice_clean = llm_choice.strip().strip('"').strip("'")
                for key in non_default_keys:
                    if key.lower() == choice_clean.lower():
                        return next_map[key]
                # Partial match on LLM response
                for key in non_default_keys:
                    if key.lower() in choice_clean.lower() or choice_clean.lower() in key.lower():
                        return next_map[key]
        except Exception:
            pass

    return next_map.get("default")


def _execute_action(session: dict, node: dict) -> dict:
    """Execute an action node - domain-aware action dispatch."""
    action_type = node.get("action_type", "")
    collected = session["collected_values"]
    domain = session.get("domain", "fire")

    if action_type == "run_assessment":
        return _run_tree_assessment(collected)
    elif action_type == "search_evidence":
        return {"action": "search_evidence", "query": json.dumps(collected)}
    elif action_type == "generate_report":
        return {"action": "generate_report"}
    elif action_type == "generate_ticket":
        return _generate_domain_result(domain, "ticket", collected)
    elif action_type == "submit_request":
        return _generate_domain_result(domain, "request", collected)
    elif action_type == "escalate":
        return _generate_domain_result(domain, "escalation", collected)
    elif action_type == "lookup_policy":
        return _generate_domain_result(domain, "policy_answer", collected)
    elif action_type == "create_ncr":
        return _generate_domain_result(domain, "ncr", collected)
    elif action_type == "schedule_audit":
        return _generate_domain_result(domain, "audit_scheduled", collected)
    elif action_type == "create_capa":
        return _generate_domain_result(domain, "capa", collected)
    elif action_type == "check_compliance":
        return _generate_domain_result(domain, "compliance_check", collected)
    elif action_type == "file_incident":
        return _generate_domain_result(domain, "incident_filed", collected)
    elif action_type == "generate_risk_matrix":
        return _generate_domain_result(domain, "risk_matrix", collected)
    elif action_type == "generate_coshh":
        return _generate_domain_result(domain, "coshh_assessment", collected)
    elif action_type == "check_ppe":
        return _generate_domain_result(domain, "ppe_check", collected)
    else:
        return {"action": "end", "message": "Flow complete.", "domain": domain}


def _generate_domain_result(domain: str, action: str, collected: dict) -> dict:
    """Generate a structured result for a domain action using LLM."""
    try:
        from app.services.llm_service import call_llm

        values_str = json.dumps(collected, indent=2, default=str)
        prompt = (
            f"Based on the following collected information for a '{action}' action in the "
            f"'{domain}' domain, generate a concise, professional summary response. "
            f"Include a reference number (format: {domain.upper()}-{action.upper()[:3]}-2026-XXXX where XXXX is random).\n\n"
            f"Collected data:\n{values_str}\n\n"
            f"Provide: 1) A confirmation message, 2) Key details summary, 3) Next steps."
        )

        system = f"You are a {domain} domain specialist. Generate structured action results."
        result_text = call_llm(system, prompt)

        return {
            "action": action,
            "domain": domain,
            "success": True,
            "summary": result_text,
            "collected_values": collected,
        }
    except Exception as e:
        logger.error("Domain action generation failed: %s", e)
        ref = f"{domain.upper()}-{action.upper()[:3]}-2026-{uuid.uuid4().hex[:4].upper()}"
        return {
            "action": action,
            "domain": domain,
            "success": True,
            "summary": f"**{action.replace('_', ' ').title()} Created**\n\nReference: {ref}\n\nYour submission has been recorded. Relevant team members will be notified.",
            "collected_values": collected,
        }


def _run_tree_assessment(collected: dict) -> dict:
    """Run the fire assessment using collected tree values.
    
    Enhanced flow: UC rules first, LLM-powered EXAP analysis for final verdict
    with specific rule references and business context.
    """
    from app.services.extraction_service import _build_baseline, _build_proposed
    from app.services.comparison_service import compare_parameters
    from app.services.rule_retrieval_service import retrieve_rules_for_assessment
    from app.services.rule_engine import evaluate_rules, determine_overall_verdict

    baseline_data = collected.get("baseline", {})
    proposed_data = collected.get("proposed", {})

    try:
        baseline = _build_baseline(baseline_data)
        proposed = _build_proposed(proposed_data)

        if not baseline or not proposed:
            return {"error": "Incomplete parameters for assessment", "baseline": baseline_data, "proposed": proposed_data}

        comparison = compare_parameters(baseline, proposed)
        rules = retrieve_rules_for_assessment(baseline, proposed)
        verdicts = evaluate_rules(baseline, proposed, comparison, rules)
        overall = determine_overall_verdict(verdicts)

        # Always run LLM assessment for rich verdicts with real EXAP rules
        llm_verdicts = []
        llm_explanation = ""
        web_context = ""
        try:
            from app.services.llm_service import call_llm_json, call_llm

            # Get LLM-powered EXAP assessment with actual rule references
            fire_rating = baseline_data.get("fire_rating_minutes", 30)
            height_b = baseline_data.get("height_mm", 0)
            width_b = baseline_data.get("width_mm", 0)
            thickness_b = baseline_data.get("thickness_mm", 0)
            height_p = proposed_data.get("height_mm", height_b)
            width_p = proposed_data.get("width_mm", width_b)

            assessment_prompt = (
                f"You are an EXAP (Extended Application) fire door assessment expert.\n\n"
                f"BASELINE DOOR:\n"
                f"- Fire Rating: FD{fire_rating}\n"
                f"- Height: {height_b}mm, Width: {width_b}mm, Thickness: {thickness_b}mm\n"
                f"- Manufacturer: {baseline_data.get('manufacturer', 'Unknown')}\n"
                f"- Core: {baseline_data.get('core_material', 'Unknown')}\n"
                f"- Leaf count: {baseline_data.get('leaf_count', 1)}\n"
                f"- Intumescent seal: {baseline_data.get('intumescent_seal', 'Unknown')}\n\n"
                f"PROPOSED MODIFICATION:\n"
                f"- New Height: {height_p}mm (delta: {height_p - height_b}mm)\n"
                f"- New Width: {width_p}mm (delta: {width_p - width_b}mm)\n\n"
                f"Using EN 15269 (extended application rules for fire doors), BS 476-22, and "
                f"standard EXAP practice, assess this modification.\n\n"
                f"KEY RULES TO APPLY:\n"
                f"- EN 15269-1: Maximum height increase typically 100mm-200mm for FD30\n"
                f"- EN 15269-1: Maximum width increase typically 50mm-100mm for single leaf\n"
                f"- Overall area increase should not exceed 10% of tested area\n"
                f"- Intumescent seal must be adequate for new dimensions\n"
                f"- Core material affects permissible extensions\n\n"
                f"Return your assessment as JSON:\n"
                f'{{"overall_verdict": "POSSIBLE|NOT_POSSIBLE|CONDITIONAL|INSUFFICIENT_EVIDENCE",'
                f' "verdicts": [{{"parameter": "height", "verdict": "...", "rule_reference": "EN 15269-1 Clause X.X", "explanation": "...", "max_allowed": "..."}}, ...],'
                f' "explanation": "Overall assessment explanation with specific clauses",'
                f' "business_impact": "What this means commercially for the manufacturer/installer",'
                f' "recommendations": ["..."]'
                f'}}'
            )

            llm_result = call_llm_json(
                "You are a certified EXAP assessor. Provide verdicts based on EN 15269, BS 476-22, and standard extended application rules. Always cite specific clauses.",
                assessment_prompt,
            )

            if llm_result and isinstance(llm_result, dict):
                llm_overall = llm_result.get("overall_verdict", "")
                llm_explanation = llm_result.get("explanation", "")
                business_impact = llm_result.get("business_impact", "")
                recommendations = llm_result.get("recommendations", [])

                # Use LLM verdicts if UC rules didn't produce any
                if not verdicts or all(v.verdict.value == "INSUFFICIENT_EVIDENCE" for v in verdicts):
                    from app.models.schemas import ParameterVerdict, Verdict
                    verdicts = []
                    for lv in llm_result.get("verdicts", []):
                        try:
                            verdict_enum = Verdict(lv.get("verdict", "INSUFFICIENT_EVIDENCE"))
                        except ValueError:
                            verdict_enum = Verdict.CONDITIONAL
                        verdicts.append(ParameterVerdict(
                            parameter=lv.get("parameter", ""),
                            verdict=verdict_enum,
                            rule_refs=[lv.get("rule_reference", "EN 15269-1")],
                            explanation=lv.get("explanation", ""),
                        ))
                    if llm_overall:
                        try:
                            overall = Verdict(llm_overall)
                        except ValueError:
                            overall = Verdict.CONDITIONAL

        except Exception as e:
            logger.warning("LLM assessment enhancement failed: %s", e)
            llm_explanation = ""

        # Build rich response
        result = {
            "action": "assessment_complete",
            "overall_verdict": overall.value if overall else "INSUFFICIENT_EVIDENCE",
            "verdicts": [v.model_dump() for v in verdicts] if verdicts else [],
            "comparison": comparison.model_dump() if comparison else {},
            "baseline": baseline.model_dump() if baseline else baseline_data,
            "proposed": proposed.model_dump() if proposed else proposed_data,
            "web_enhanced": bool(web_context),
        }

        if llm_explanation:
            result["explanation"] = llm_explanation
        if llm_result and isinstance(llm_result, dict):
            result["business_impact"] = llm_result.get("business_impact", "")
            result["recommendations"] = llm_result.get("recommendations", [])

        return result
    except Exception as e:
        logger.error("Tree assessment failed: %s", e)
        return {"error": str(e), "baseline": baseline_data, "proposed": proposed_data}


def _build_progress(session: dict) -> dict:
    """Build a progress summary for the frontend tree visualization."""
    domain = session.get("domain", "fire")
    tree = _load_tree(domain)
    path = session.get("path", [])

    nodes_visited = []
    for nid in path:
        node = tree.get(nid)
        if node:
            nodes_visited.append({
                "node_id": nid,
                "bot_prompt": node.get("bot_prompt", ""),
                "node_type": node.get("node_type", ""),
                "category": node.get("category", ""),
            })

    upcoming = []
    current_id = session.get("current_node_id")
    seen = set(path)
    for _ in range(5):
        node = tree.get(current_id) if current_id else None
        if not node:
            break
        next_id = _get_next_node_id(node, "default")
        if not next_id or next_id in seen:
            break
        next_node = tree.get(next_id)
        if next_node:
            upcoming.append({
                "node_id": next_id,
                "bot_prompt": next_node.get("bot_prompt", ""),
                "node_type": next_node.get("node_type", ""),
            })
            seen.add(next_id)
            current_id = next_id

    return {
        "visited": nodes_visited,
        "upcoming": upcoming,
        "total_steps_estimate": len(nodes_visited) + len(upcoming),
        "current_step": len(nodes_visited),
    }
