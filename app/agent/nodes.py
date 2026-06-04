"""LangGraph node functions for the multi-domain assessment agent."""
from __future__ import annotations

import json
import logging
import re
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.agent.prompts import ROUTER_SYSTEM_PROMPT, FOLLOWUP_GENERATION_PROMPT
from app.agent.state import AssessmentState
from app.services.agent_registry import AGENTS, detect_domain, get_agent

logger = logging.getLogger(__name__)


def _get_state_context(state: AssessmentState) -> str:
    """Build a context summary from current state for the LLM."""
    parts = []
    if state.get("baseline"):
        b = state["baseline"]
        info = []
        if b.get("manufacturer"):
            info.append(f"Manufacturer: {b['manufacturer']}")
        if b.get("fire_rating_minutes"):
            info.append(f"Rating: FD{b['fire_rating_minutes']}")
        if b.get("height_mm"):
            info.append(f"Height: {b['height_mm']}mm")
        if b.get("width_mm"):
            info.append(f"Width: {b['width_mm']}mm")
        if b.get("thickness_mm"):
            info.append(f"Thickness: {b['thickness_mm']}mm")
        if b.get("leaf_count"):
            info.append(f"Leaves: {b['leaf_count']}")
        if info:
            parts.append(f"Baseline: {', '.join(info)}")
    if state.get("proposed"):
        p = state["proposed"]
        info = []
        if p.get("height_mm"):
            info.append(f"Height: {p['height_mm']}mm")
        if p.get("width_mm"):
            info.append(f"Width: {p['width_mm']}mm")
        if p.get("thickness_mm"):
            info.append(f"Thickness: {p['thickness_mm']}mm")
        if info:
            parts.append(f"Proposed: {', '.join(info)}")
    if state.get("missing_params"):
        parts.append(f"Missing: {', '.join(state['missing_params'])}")
    if state.get("overall_verdict"):
        parts.append(f"Verdict: {state['overall_verdict']}")
    return "; ".join(parts) if parts else "No parameters extracted yet."


def _call_llm(system_prompt: str, user_message: str) -> str:
    """Call the configured LLM endpoint."""
    from app.services.llm_service import call_llm
    return call_llm(system_prompt, user_message) or ""


def _extract_from_text(text: str, existing_baseline: dict | None, existing_proposed: dict | None) -> dict:
    """Run parameter extraction on text."""
    from app.services.extraction_service import extract_parameters
    from app.models.schemas import DoorBaseline, DoorProposed

    eb = DoorBaseline(**existing_baseline) if existing_baseline else None
    ep = DoorProposed(**existing_proposed) if existing_proposed else None

    baseline, proposed, missing, follow_ups = extract_parameters(text, eb, ep)

    return {
        "baseline": baseline.model_dump() if baseline else None,
        "proposed": proposed.model_dump() if proposed else None,
        "missing_params": missing,
        "follow_ups": [fq.model_dump() for fq in follow_ups],
    }


# ============================================================
# GRAPH NODES
# ============================================================

def router_node(state: AssessmentState) -> dict[str, Any]:
    """Classify intent and decide next action based on the latest user message.

    Supports multi-domain detection and inter-agent handoff suggestions.
    """
    # If a tree session is active, always route to tree_node
    tree_session = state.get("tree_session")
    if tree_session and not tree_session.get("is_complete"):
        return {"intent": "tree"}

    messages = state.get("messages", [])
    if not messages:
        return {"intent": "greeting", "response_text": "Welcome! Select an agent domain to get started."}

    last_msg = messages[-1]
    user_text = last_msg.content if hasattr(last_msg, "content") else str(last_msg)
    text_lower = user_text.lower()

    # --- Domain detection / handoff ---
    active_domain = state.get("active_domain")
    detected_domain = detect_domain(user_text)

    # If user's message belongs to a different domain than currently active, suggest handoff
    if active_domain and detected_domain and detected_domain != active_domain:
        target_agent = get_agent(detected_domain)
        if target_agent:
            handoff_msg = (
                f"That sounds like a **{target_agent['name']}** question. "
                f"Would you like me to transfer you to the {target_agent['name']} agent?\n\n"
                f"*Click the agent selector to switch, or I'll do my best here.*"
            )
            return {"intent": "handoff", "response_text": handoff_msg, "handoff_domain": detected_domain}

    # --- Standard intent classification ---
    # Report request
    if re.search(r"\b(generate|create|download|export)\b.*\b(report|pdf|summary)\b", text_lower):
        return {"intent": "report"}

    # Document extraction / email pasting (long text with specs, or explicit mention)
    is_extraction = bool(
        re.search(r"\b(extract|parse|upload|attach|ingest)\b.*\b(document|pdf|email|file|spec)\b", text_lower)
        or re.search(r"\b(draft|send|write)\b.*\b(email|follow.?up)\b", text_lower)
        or (len(user_text) > 300 and re.search(r"\b(dear|hi|subject|ref|test|spec|fire\s*door|fd\d+)\b", text_lower))
    )
    if is_extraction:
        return {"intent": "extraction"}

    # Evidence search
    if re.search(r"\b(evidence|test\s+report|certification|certificate)\b", text_lower):
        return {"intent": "evidence"}

    # Distinguish Q&A from assessment: questions about rules
    is_question = bool(
        re.search(r"^(what|how|can|is|are|does|do|which|where|when|why)\b", text_lower)
        or re.search(r"\b(maximum|minimum|allowed|permitted|limit|rule|standard|regulation)\b", text_lower)
        and not re.search(r"\b(i\s+have|we\s+have|tested\s+at|baseline)\b", text_lower)
    )

    has_specific_door_data = bool(
        re.search(r"\d+\s*mm", text_lower)
        or re.search(r"\d+\s*(height|width|thick)", text_lower)
        or re.search(r"\b(tested|baseline|certified)\s+(?:at|size|dim)", text_lower)
        or re.search(r"\b(i\s+have|we\s+have)\b", text_lower)
    )

    if is_question and not has_specific_door_data and not state.get("missing_params"):
        return {"intent": "qa"}

    # Assessment-related (fire domain specific)
    is_assessment = bool(
        re.search(r"\bfd\s*\d+\b", text_lower, re.IGNORECASE)
        or re.search(r"\b(halspan|premdor|jeld.?wen|moralt|vicaima)\b", text_lower, re.IGNORECASE)
        or re.search(r"\b(fire\s*door|door\s*leaf|single\s*leaf|double\s*leaf)\b", text_lower, re.IGNORECASE)
        or re.search(r"\d+\s*mm", text_lower)
        or re.search(r"\d+\s*(height|width|thick)", text_lower)
        or re.search(r"\b(increase|decrease|reduce|modify|change)\b", text_lower)
        or re.search(r"\b(tested|baseline|certified)\b", text_lower)
        or re.search(r"\b(i\s+have|we\s+have)\b.*\b(door|fd)\b", text_lower, re.IGNORECASE)
        or re.search(r"\b(intumescent|seal)\b", text_lower)
    )

    # If we have pending follow-ups and user sends anything with numbers or specs
    if state.get("missing_params") and (re.search(r"\d+", text_lower) or is_assessment):
        return {"intent": "follow_up"}

    # If baseline exists but no meaningful proposed, and user asks something generic
    proposed = state.get("proposed")
    proposed_has_data = proposed and any(
        proposed.get(k) for k in ("height_mm", "width_mm", "thickness_mm")
    )
    if state.get("baseline") and not proposed_has_data:
        is_generic = bool(re.search(
            r"\b(what\s*next|what\s*now|continue|proceed|go\s*ahead|next\s*step|what\s*do|ok|done)\b",
            text_lower,
        ))
        if is_generic:
            return {"intent": "follow_up", "missing_params": ["proposed_modification"]}

    if is_assessment:
        return {"intent": "assessment"}

    # If a domain was detected but not currently active, auto-route to tree
    if detected_domain and not active_domain:
        return {"intent": "tree", "active_domain": detected_domain}

    return {"intent": "qa"}


def extract_node(state: AssessmentState) -> dict[str, Any]:
    """Extract door parameters from the latest user message.

    Context-aware: if we're filling in missing baseline params, route new
    dimension values into baseline rather than proposed.
    """
    messages = state.get("messages", [])
    if not messages:
        return {}

    last_msg = messages[-1]
    user_text = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

    existing_baseline = state.get("baseline") or {}
    existing_proposed = state.get("proposed") or {}
    missing = state.get("missing_params", [])

    # Determine context: are we filling baseline or proposing changes?
    baseline_missing = any(
        p in missing
        for p in ("baseline_height_mm", "baseline_width_mm", "baseline_thickness_mm", "baseline_configuration")
    )
    has_change_language = bool(re.search(
        r"\b(increase|decrease|reduce|modify|change|new|proposed)\b", user_text.lower()
    ))
    # "to" only counts as change language if followed by a number (e.g., "to 2100mm")
    has_to_number = bool(re.search(r"\bto\s+\d+", user_text.lower()))
    is_followup_answer = baseline_missing and not has_change_language and not has_to_number

    # Extract a numeric value from the user's message
    extracted_value = None
    extracted_param = None

    # Pattern: "height of the door = 2000mm", "height = 2000", "height: 2000mm"
    h_match = re.search(r"\bheight\b.*?(\d+(?:\.\d+)?)\s*(?:mm)?\s*$", user_text, re.IGNORECASE)
    w_match = re.search(r"\bwidth\b.*?(\d+(?:\.\d+)?)\s*(?:mm)?\s*$", user_text, re.IGNORECASE)
    t_match = re.search(r"\bthick(?:ness)?\b.*?(\d+(?:\.\d+)?)\s*(?:mm)?\s*$", user_text, re.IGNORECASE)

    if h_match:
        extracted_value = float(h_match.group(1))
        extracted_param = "height_mm"
    elif w_match:
        extracted_value = float(w_match.group(1))
        extracted_param = "width_mm"
    elif t_match:
        extracted_value = float(t_match.group(1))
        extracted_param = "thickness_mm"
    else:
        # Bare numeric: "2000mm", "926", "44mm"
        bare_match = re.search(r"^[=:\s]*(\d+(?:\.\d+)?)\s*(?:mm)?\s*$", user_text.strip())
        if bare_match:
            extracted_value = float(bare_match.group(1))
            # Assign to the first missing param
            if "baseline_height_mm" in missing:
                extracted_param = "height_mm"
            elif "baseline_width_mm" in missing:
                extracted_param = "width_mm"
            elif "baseline_thickness_mm" in missing:
                extracted_param = "thickness_mm"

    # If this is a follow-up answer providing a single dimension, apply it directly
    if is_followup_answer and extracted_value and extracted_param:
        new_baseline = {**existing_baseline}
        new_baseline[extracted_param] = extracted_value
        new_proposed = existing_proposed if existing_proposed else None

        # Re-evaluate missing
        from app.services.extraction_service import _identify_missing, _generate_followups, _build_baseline, _build_proposed
        baseline_obj = _build_baseline(new_baseline) if isinstance(new_baseline, dict) else None
        proposed_obj = _build_proposed(new_proposed) if isinstance(new_proposed, dict) else None
        new_missing = _identify_missing(baseline_obj, proposed_obj)
        new_follow_ups = [fq.model_dump() for fq in _generate_followups(new_missing)]

        final_baseline = baseline_obj.model_dump() if baseline_obj else new_baseline
        final_proposed = proposed_obj.model_dump() if proposed_obj else new_proposed

        return {
            "baseline": final_baseline,
            "proposed": final_proposed,
            "missing_params": new_missing,
            "follow_ups": new_follow_ups,
        }

    # For non-followup messages (or multi-value answers), use the full extraction pipeline
    from app.services.extraction_service import _identify_missing, _generate_followups, _build_baseline, _build_proposed
    from app.models.schemas import DoorBaseline, DoorProposed

    eb = DoorBaseline(**existing_baseline) if existing_baseline else None
    ep = DoorProposed(**existing_proposed) if existing_proposed else None

    result = _extract_from_text(user_text, eb, ep)

    new_baseline = result["baseline"]
    new_proposed = result["proposed"]

    # Context-aware routing: if answering baseline questions, move proposed → baseline
    if is_followup_answer and new_proposed and isinstance(new_proposed, dict):
        if not new_baseline:
            new_baseline = {**existing_baseline} if existing_baseline else {}
        if isinstance(new_baseline, dict):
            for key in ("height_mm", "width_mm", "thickness_mm"):
                val = new_proposed.get(key)
                if val and not new_baseline.get(key):
                    new_baseline[key] = val
                    new_proposed[key] = None

    # Ensure existing state is preserved
    if existing_baseline and isinstance(new_baseline, dict):
        merged = {**existing_baseline}
        for k, v in (new_baseline or {}).items():
            if v is not None:
                merged[k] = v
        new_baseline = merged
    elif existing_baseline and not new_baseline:
        new_baseline = existing_baseline

    if existing_proposed and isinstance(new_proposed, dict):
        merged = {**existing_proposed}
        for k, v in (new_proposed or {}).items():
            if v is not None:
                merged[k] = v
        new_proposed = merged
    elif existing_proposed and not new_proposed:
        new_proposed = existing_proposed

    # Re-evaluate missing params
    baseline_obj = _build_baseline(new_baseline) if isinstance(new_baseline, dict) else None
    proposed_obj = _build_proposed(new_proposed) if isinstance(new_proposed, dict) else None
    new_missing = _identify_missing(baseline_obj, proposed_obj)
    new_follow_ups = [fq.model_dump() for fq in _generate_followups(new_missing)]

    final_baseline = baseline_obj.model_dump() if baseline_obj else new_baseline
    final_proposed = proposed_obj.model_dump() if proposed_obj else new_proposed

    return {
        "baseline": final_baseline,
        "proposed": final_proposed,
        "missing_params": new_missing,
        "follow_ups": new_follow_ups,
    }


def compare_node(state: AssessmentState) -> dict[str, Any]:
    """Run deterministic numerical comparison."""
    from app.models.schemas import DoorBaseline, DoorProposed
    from app.services.comparison_service import compare_parameters

    baseline_data = state.get("baseline")
    proposed_data = state.get("proposed")

    if not baseline_data or not proposed_data:
        return {"comparison": None}

    try:
        baseline = DoorBaseline(**baseline_data)
        proposed = DoorProposed(**proposed_data)
        comparison = compare_parameters(baseline, proposed)
        return {"comparison": comparison.model_dump()}
    except Exception as e:
        logger.error("Comparison failed: %s", e)
        return {"comparison": None}


def evaluate_node(state: AssessmentState) -> dict[str, Any]:
    """Evaluate EXAP rules against comparison results."""
    from app.models.schemas import DoorBaseline, DoorProposed, NumericalComparison
    from app.services.rule_retrieval_service import retrieve_rules_for_assessment
    from app.services.rule_engine import evaluate_rules as eval_rules, determine_overall_verdict

    baseline_data = state.get("baseline")
    proposed_data = state.get("proposed")
    comparison_data = state.get("comparison")

    if not baseline_data or not proposed_data or not comparison_data:
        return {"verdicts": [], "overall_verdict": None}

    try:
        baseline = DoorBaseline(**baseline_data)
        proposed = DoorProposed(**proposed_data)
        comparison = NumericalComparison(**comparison_data)

        rules = retrieve_rules_for_assessment(baseline, proposed)
        verdicts = eval_rules(baseline, proposed, comparison, rules)
        overall = determine_overall_verdict(verdicts)

        return {
            "verdicts": [v.model_dump() for v in verdicts],
            "overall_verdict": overall.value if overall else None,
        }
    except Exception as e:
        logger.error("Rule evaluation failed: %s", e)
        return {"verdicts": [], "overall_verdict": None}


def followup_node(state: AssessmentState) -> dict[str, Any]:
    """Generate a consultative follow-up response acknowledging progress."""
    baseline = state.get("baseline")
    missing = state.get("missing_params", [])
    follow_ups = state.get("follow_ups", [])

    lines = []

    # Acknowledge what we know (including newly provided info)
    if baseline:
        acknowledged = []
        if baseline.get("manufacturer"):
            acknowledged.append(f"**{baseline['manufacturer']}**")
        if baseline.get("fire_rating_minutes"):
            acknowledged.append(f"**FD{baseline['fire_rating_minutes']}**")
        if baseline.get("leaf_count"):
            acknowledged.append(f"**{'single' if baseline['leaf_count'] == 1 else 'double'} leaf**")
        dims = []
        if baseline.get("height_mm"):
            dims.append(f"{baseline['height_mm']:.0f}mm H")
        if baseline.get("width_mm"):
            dims.append(f"{baseline['width_mm']:.0f}mm W")
        if baseline.get("thickness_mm"):
            dims.append(f"{baseline['thickness_mm']:.0f}mm T")
        if dims:
            acknowledged.append(f"**{' x '.join(dims)}**")
        if acknowledged:
            lines.append(f"Got it. Your door: {', '.join(acknowledged)}.\n")

    # Ask for what's still missing
    if "proposed_modification" in missing:
        lines.append("Now I need to know **what modification you'd like to make**. For example:\n")
        lines.append("- \"Increase height to 2100mm\"")
        lines.append("- \"Change width to 950mm\"")
        lines.append("- \"Reduce thickness to 40mm\"")
        lines.append("\n**What change are you proposing?**")
    elif "baseline_configuration" in missing:
        lines.append("To begin the assessment, I need the **baseline (tested) door configuration**:\n")
        lines.append("- Manufacturer and product name")
        lines.append("- Fire rating (FD30, FD60, etc.)")
        lines.append("- Tested dimensions (height x width x thickness in mm)")
        lines.append("- Leaf configuration (single or double)")
        lines.append("\n**Please describe the tested door.**")
    elif missing:
        lines.append("Almost there! I still need:\n")
        for fq in follow_ups[:3]:
            q = fq.get("question", "") if isinstance(fq, dict) else str(fq)
            if q:
                lines.append(f"- {q}")
        if not any(fq.get("question") for fq in follow_ups[:3] if isinstance(fq, dict)):
            for m in missing:
                lines.append(f"- {m.replace('_', ' ').title()}")

    response = "\n".join(lines)
    return {"response_text": response}


def verdict_node(state: AssessmentState) -> dict[str, Any]:
    """Build the final verdict response text and assessment snapshot."""
    verdicts = state.get("verdicts", [])
    overall = state.get("overall_verdict")
    baseline = state.get("baseline")
    comparison = state.get("comparison")

    lines = []
    if overall:
        lines.append(f"## Assessment Complete\n")
        lines.append(f"**Overall Verdict: {overall}**\n")

    if verdicts:
        lines.append("### Parameter Verdicts:\n")
        for v in verdicts:
            param = v.get("parameter", "").replace("_", " ").title()
            verdict = v.get("verdict", "UNKNOWN")
            explanation = v.get("explanation", "")
            lines.append(f"- **{param}**: {verdict}")
            if explanation:
                lines.append(f"  {explanation}")

    lines.append("\n---")
    lines.append("*This is a decision-support tool only. Final compliance must be confirmed by a qualified professional.*")
    lines.append("\nType 'generate report' to create a full EXAP PDF report.")

    snapshot = {
        "baseline": baseline,
        "proposed": state.get("proposed"),
        "comparison": comparison,
        "verdicts": verdicts,
        "overall_verdict": overall,
        "evidence": state.get("evidence", []),
        "follow_ups": [],
    }

    return {"response_text": "\n".join(lines), "assessment_snapshot": snapshot, "follow_ups": []}


def qa_node(state: AssessmentState) -> dict[str, Any]:
    """Handle general Q&A with LLM + web search + intelligence data for real-time answers."""
    messages = state.get("messages", [])
    if not messages:
        return {"response_text": "How can I help you?"}

    last_msg = messages[-1]
    user_text = last_msg.content if hasattr(last_msg, "content") else str(last_msg)
    active_domain = state.get("active_domain", "fire")

    # Check if this is a market/intelligence question
    intel_context = ""
    is_intel_question = bool(re.search(
        r"\b(market|news|forecast|trend|growth|stock|company|client|intel|"
        r"aerospace|automotive|semiconductor|medical|oil|gas|wind|energy|"
        r"airbus|boeing|rolls.?royce|tesla|bmw|shell|bp|tsmc|intel|samsung|"
        r"acquisition|merger|war|geopolit|regulation|expansion|contract|"
        r"who|which.*company|what.*happening|business|outlook|priority)\b",
        user_text.lower()
    ))

    if is_intel_question:
        try:
            from app.services.market_intelligence_service import (
                _last_intel_events, get_knowledge_graph, ELEMENT_CLIENTS, MARKETS
            )
            # Pull cached intelligence events
            if _last_intel_events:
                events_summary = []
                for ev in _last_intel_events[:8]:
                    events_summary.append(
                        f"- [{ev.get('market','').upper()}] {ev.get('text','')} "
                        f"(Impact: {ev.get('impact','')}, Clients: {', '.join(ev.get('clients',[])[:2])}) "
                        f"— {ev.get('explanation','')[:100]}"
                    )
                intel_context += f"\n\n**LIVE INTELLIGENCE DATA (from Nimble + Tavily search):**\n" + "\n".join(events_summary)

            # Add knowledge graph context
            graph = get_knowledge_graph()
            if graph.get("nodes"):
                key_nodes = [n for n in graph["nodes"] if n.get("importance") == "high" or n.get("growth_signal") == "expanding"]
                if key_nodes:
                    intel_context += "\n\n**KEY ENTITIES (high importance / expanding):**\n"
                    for n in key_nodes[:6]:
                        intel_context += f"- {n['name']} ({n.get('type','')}) — {n.get('growth_signal','stable')}\n"

            # Also do a targeted Nimble search for the user's specific question
            from app.services.nimble_search import search_news
            nimble_results = search_news(user_text, max_results=3, time_range="week")
            if nimble_results.get("results"):
                intel_context += "\n\n**FRESH SEARCH RESULTS (Nimble):**\n"
                for r in nimble_results["results"][:3]:
                    content = r.get("content", r.get("snippet", ""))
                    intel_context += f"- {r.get('title','')}: {content[:150]}\n  Source: {r.get('url','')}\n"
        except Exception as e:
            logger.debug("Intel context fetch: %s", e)

    # Try web search for factual/regulatory questions
    web_context = ""
    try:
        from app.services.web_search_service import search_web_simple
        web_context = search_web_simple(user_text, domain=active_domain or "fire")
    except Exception:
        pass

    system_prompt = (
        "You are an expert EXAP fire door assessment specialist AND market intelligence analyst "
        "for Element Materials Technology (Element Warwick) — a global leader in testing, inspection, "
        "and certification services across aerospace, automotive, oil & gas, semiconductor, medical devices, "
        "and renewable energy sectors.\n\n"
        "You can answer questions about:\n"
        "- EXAP rules, fire door regulations, testing standards (EN 15269, BS 476-22)\n"
        "- Market intelligence, company news, industry trends\n"
        "- Element's clients and business connections\n"
        "- Geopolitical impacts on testing/certification demand\n"
        "- M&A activity, VIP visits, regulatory changes\n\n"
        "Always cite sources when using intelligence data. Be specific with numbers and names."
    )

    # Add conversation context for contextual follow-up questions
    conversation_context = ""
    baseline = state.get("baseline")
    if baseline and isinstance(baseline, dict) and any(baseline.values()):
        conversation_context += f"\n\nCurrent assessment context - Baseline door: {json.dumps({k:v for k,v in baseline.items() if v}, default=str)}"
    proposed = state.get("proposed")
    if proposed and isinstance(proposed, dict) and any(proposed.values()):
        conversation_context += f"\nProposed modification: {json.dumps({k:v for k,v in proposed.items() if v}, default=str)}"
    tree_session = state.get("tree_session")
    if tree_session and tree_session.get("is_complete"):
        conversation_context += "\n\nNote: The user just completed a decision tree assessment. They may be asking follow-up questions about the results or what to do next."

    if conversation_context:
        system_prompt += conversation_context

    if intel_context:
        system_prompt += f"\n{intel_context}"

    if web_context:
        system_prompt += f"\n\nRelevant web search results:\n{web_context[:1500]}"

    system_prompt += "\n\nBe precise, professional, and cite sources. Connect news to Element's business impact."

    response = _call_llm(system_prompt, user_text)

    # Retry without heavy context if failed
    if not response and (intel_context or web_context):
        simple_prompt = (
            "You are an expert at Element Materials Technology. Answer the question concisely.\n"
            f"{intel_context[:800] if intel_context else ''}"
        )
        response = _call_llm(simple_prompt, user_text)

    if not response:
        response = (
                "I can help you with EXAP fire door assessments and market intelligence. Here's what you can do:\n\n"
                "- **Generate a report** — if you've completed an assessment, type 'generate report'\n"
                "- **Ask about rules** — e.g., 'What is the max height increase for FD30?'\n"
                "- **Start a new assessment** — describe your door (e.g., 'I have a Halspan FD30 door')\n"
                "- **Ask about markets** — e.g., 'What's happening in aerospace?', 'Which clients are growing?'\n"
                "- **Search for evidence** — e.g., 'Find test evidence for Halspan doors'\n\n"
                "What would you like to do?"
            )

    return {"response_text": response}


def extraction_node(state: AssessmentState) -> dict[str, Any]:
    """Handle document extraction requests conversationally.

    When user pastes email/spec text or asks to extract, run the pipeline
    and present results in chat format.
    """
    messages = state.get("messages", [])
    last_msg = messages[-1] if messages else None
    user_text = last_msg.content if last_msg and hasattr(last_msg, "content") else ""

    if not user_text:
        return {"response_text": "Please paste your document text, email, or upload a file to extract information from."}

    # Check if this is a "draft email" request
    is_email_request = bool(re.search(r"\b(draft|send|write|compose)\b.*\b(email|follow.?up|letter)\b", user_text.lower()))

    if is_email_request:
        from app.services.email_draft_service import draft_follow_up_email
        from app.services.pipeline_state_service import _pipeline_cache

        # Find the most recent case with gaps
        recent_case = None
        for case in reversed(list(_pipeline_cache.values())):
            if case.get("gaps"):
                recent_case = case
                break

        if recent_case:
            email = draft_follow_up_email(
                gaps=recent_case["gaps"],
                extracted_fields=recent_case["extracted_fields"],
                customer_name=recent_case.get("customer_name", ""),
                project_reference=recent_case.get("project_name", ""),
            )
            response = (
                f"**Follow-up Email Draft**\n\n"
                f"**Subject:** {email['subject']}\n\n"
                f"---\n\n{email['body']}\n\n"
                f"---\n\n*{email['gap_count']} questions included. You can copy this email and send to the customer.*"
            )
        else:
            response = "No extraction case with gaps found. Please paste a customer email or upload documents first."
        return {"response_text": response}

    # Treat the user text as a pasted document/email — run extraction
    from app.services.extraction_agent_service import extract_from_documents
    from app.services.gap_detection_service import detect_gaps
    from app.services.pipeline_state_service import create_case, add_document, update_extraction, update_gaps

    case = create_case()
    case_id = case["case_id"]

    is_email = bool(re.search(r"(dear|hi|hello|subject|from:|to:)", user_text[:200].lower()))
    source_type = "email" if is_email else "specification"
    add_document(case_id, "pasted_text", user_text, source_type)

    result = extract_from_documents([{"filename": "pasted_text", "raw_text": user_text, "source_type": source_type}])
    extracted = result["extracted_fields"]
    update_extraction(case_id, extracted)

    gaps = detect_gaps(extracted)
    update_gaps(case_id, gaps)

    # Format response
    parts = [f"**Extraction Complete** (Case: {case_id})\n"]

    if extracted:
        parts.append(f"**{len(extracted)} fields extracted:**\n")
        for f in extracted[:10]:
            conf = f.get("confidence", 0)
            conf_icon = "✓" if conf >= 0.8 else "~" if conf >= 0.6 else "?"
            parts.append(f"- {conf_icon} **{f['field_name'].replace('_', ' ').title()}**: {f['field_value']}")

    open_gaps = [g for g in gaps if g.get("status") != "resolved"]
    if open_gaps:
        parts.append(f"\n**{len(open_gaps)} gaps identified:**\n")
        for g in open_gaps[:8]:
            priority_icon = "⚠" if g["priority"] == "high" else "•"
            parts.append(f"- {priority_icon} [{g['priority'].upper()}] {g.get('follow_up_question', g['reason'])}")
        parts.append("\n*Type 'draft email' to generate a follow-up email for the customer.*")
    else:
        parts.append("\n**All required information is present.** You can proceed to assessment.")

    return {"response_text": "\n".join(parts)}


def evidence_node(state: AssessmentState) -> dict[str, Any]:
    """Search for test evidence."""
    from app.services.evidence_search_service import search_evidence

    messages = state.get("messages", [])
    last_msg = messages[-1] if messages else None
    query = last_msg.content if last_msg and hasattr(last_msg, "content") else ""

    manufacturer = ""
    baseline = state.get("baseline")
    if baseline:
        manufacturer = baseline.get("manufacturer", "")

    results = search_evidence(query=query, manufacturer=manufacturer)

    if results:
        lines = ["I found the following evidence:\n"]
        for i, e in enumerate(results[:5], 1):
            lines.append(f"**{i}. {e.title}** [{e.confidence.value}]")
            if e.snippet:
                lines.append(f"   {e.snippet[:150]}...")
        response = "\n".join(lines)
    else:
        response = "I wasn't able to find specific evidence. Could you provide more details such as manufacturer name or test standard?"

    evidence_data = [e.model_dump() for e in results[:5]] if results else []
    return {"response_text": response, "evidence": evidence_data}


def report_node(state: AssessmentState) -> dict[str, Any]:
    """Generate EXAP assessment report."""
    from app.services.session_service import get_or_create_session, update_session_verdicts

    session_id = state.get("session_id", "")
    verdicts = state.get("verdicts", [])

    if not verdicts:
        return {"response_text": "No assessment has been completed yet. Please provide door details for assessment first."}

    from app.services.report_service import generate_report
    try:
        report = generate_report(session_id)
        if report:
            response = (
                f"Report generated successfully.\n\n"
                f"**Report ID:** {report.report_id[:8]}\n"
                f"**Title:** {report.title}\n\n"
                f"You can download the PDF from the report panel."
            )
        else:
            response = "Report generation failed. Please try again."
    except Exception as e:
        logger.error("Report generation failed: %s", e)
        response = "Report generation encountered an error. Please try again."

    return {"response_text": response}


def tree_node(state: AssessmentState) -> dict[str, Any]:
    """Handle tree-driven conversation flow.

    If a tree session is active, process the user's input as a response to the current
    tree node, advance to the next node, and build the response. Supports multiple domains.
    """
    from app.services.decision_tree_service import respond_to_node as tree_respond, start_tree_session, get_tree_state

    messages = state.get("messages", [])
    last_msg = messages[-1] if messages else None
    user_text = last_msg.content if last_msg and hasattr(last_msg, "content") else ""

    tree_session = state.get("tree_session")
    active_domain = state.get("active_domain", "fire")

    if not tree_session:
        result = start_tree_session(domain=active_domain)
        return {
            "tree_session": result,
            "active_domain": active_domain,
            "response_text": _format_tree_response(result),
        }

    # Process user input against the current tree node
    session_id = tree_session.get("session_id", "")
    result = tree_respond(session_id, user_text)

    if result.get("error"):
        return {"response_text": f"Error: {result['error']}"}

    # If tree is complete with action result, transfer collected values to state
    if result.get("is_complete") and result.get("action_result"):
        collected = result.get("collected_values", {})
        action_result = result["action_result"]

        new_state = {
            "tree_session": result,
            "baseline": collected.get("baseline"),
            "proposed": collected.get("proposed"),
        }

        if action_result.get("action") == "assessment_complete":
            new_state["verdicts"] = action_result.get("verdicts", [])
            new_state["overall_verdict"] = action_result.get("overall_verdict")
            new_state["comparison"] = action_result.get("comparison")
            new_state["response_text"] = _format_assessment_result(action_result)
            new_state["assessment_snapshot"] = {
                "baseline": collected.get("baseline"),
                "proposed": collected.get("proposed"),
                "verdicts": action_result.get("verdicts", []),
                "overall_verdict": action_result.get("overall_verdict"),
                "comparison": action_result.get("comparison"),
            }
        else:
            new_state["response_text"] = _format_tree_response(result)

        return new_state

    # Update tree session and format response
    return {
        "tree_session": result,
        "response_text": _format_tree_response(result),
    }


def _format_tree_response(result: dict) -> str:
    """Format a tree node result for the chat response."""
    node = result.get("current_node")
    if not node:
        return "Assessment flow complete."

    lines = []
    prompt = node.get("bot_prompt", "")
    lines.append(prompt)

    node_type = node.get("node_type", "")
    if node_type == "option_select" or node_type == "root":
        options = node.get("options", [])
        if options:
            lines.append("")
            for i, opt in enumerate(options, 1):
                lines.append(f"{i}. {opt}")
            lines.append("\n*Select an option above or type your choice.*")
    elif node_type == "value_entry":
        vc = node.get("value_config") or {}
        unit = vc.get("unit", "")
        placeholder = vc.get("placeholder", "")
        if unit:
            lines.append(f"\n*Enter value in {unit}*")
        if placeholder:
            lines.append(f"*Example: {placeholder}*")

    validation_error = result.get("validation_error")
    if validation_error:
        lines.insert(0, f"⚠️ {validation_error}\n")

    return "\n".join(lines)


def _format_assessment_result(action_result: dict) -> str:
    """Format a completed tree assessment into response text."""
    if action_result.get("error"):
        return f"Assessment could not be completed: {action_result['error']}"

    overall = action_result.get("overall_verdict", "UNKNOWN")
    verdicts = action_result.get("verdicts", [])

    lines = ["## Assessment Complete\n"]
    lines.append(f"**Overall Verdict: {overall}**\n")

    if verdicts:
        lines.append("### Parameter Verdicts:\n")
        for v in verdicts:
            param = v.get("parameter", "").replace("_", " ").title()
            verdict = v.get("verdict", "UNKNOWN")
            explanation = v.get("explanation", "")
            lines.append(f"- **{param}**: {verdict}")
            if explanation:
                lines.append(f"  {explanation}")

    lines.append("\n---")
    lines.append("*This is a decision-support tool only.*")
    lines.append("\nType 'generate report' to create a full EXAP PDF report.")
    return "\n".join(lines)
