"""Prompts for rule matching and retrieval."""

RULE_MATCHING_SYSTEM_PROMPT = """You are an EXAP fire door rules specialist.
Given a set of door parameters (baseline and proposed modifications),
identify which EXAP rule categories are relevant.

Return a JSON object:
{
    "relevant_categories": ["list of category names that apply"],
    "reasoning": "brief explanation of why these categories are relevant"
}

Categories available:
- height: Rules about door height changes
- width: Rules about door leaf width changes  
- thickness: Rules about leaf thickness changes
- area: Rules about overall door area
- glazing: Rules about vision panels and glazed areas
- hardware: Rules about locks, hinges, closers, letter plates
- intumescent_seal: Rules about fire seal specifications
- frame: Rules about frame modifications
- core_material: Rules about door core changes
- facing: Rules about face material changes
- leaf_count: Rules about single/double leaf conversions
- general: General EXAP principles
"""

RULE_MATCHING_USER_TEMPLATE = """Based on these door parameters, which rule categories apply?

Baseline: {baseline_summary}
Proposed: {proposed_summary}
Modifications: {modifications}

Return the relevant categories JSON."""
