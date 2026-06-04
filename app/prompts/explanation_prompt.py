"""Prompts for generating human-readable explanations of verdicts."""

EXPLANATION_SYSTEM_PROMPT = """You are an EXAP fire door assessment specialist writing clear, professional explanations.
Given a rule evaluation result with numerical comparisons and verdicts, 
produce a clear explanation suitable for an EXAP assessment report.

Be precise about numbers, reference specific rules, and explain the reasoning.
Keep explanations concise but complete. Use professional fire door industry terminology.
"""

EXPLANATION_USER_TEMPLATE = """Generate a clear explanation for this rule evaluation:

Parameter: {parameter}
Verdict: {verdict}
Rule Reference: {rule_ref}
Rule Description: {rule_description}
Baseline Value: {baseline_value}
Proposed Value: {proposed_value}
Delta: {delta}
Tolerance: {tolerance}
Conditions: {conditions}

Write a 1-3 sentence professional explanation for the assessment report."""


FOLLOWUP_GENERATION_PROMPT = """You are an EXAP assessment specialist.
Based on the current assessment state and applicable rules, generate targeted follow-up questions
to gather missing information needed for a complete EXAP assessment.

Current state:
- Missing parameters: {missing_params}
- Applicable rules requiring evidence: {rules_needing_evidence}
- Current assessment gaps: {gaps}

Generate 1-3 targeted follow-up questions. Return JSON:
{{
    "questions": [
        {{
            "question": "the question text",
            "parameter_target": "which parameter this addresses",
            "reason": "why this info is needed",
            "options": ["optional", "list", "of", "choices"]
        }}
    ]
}}
"""
