"""Prompts for generating follow-up questions based on missing assessment data."""

FOLLOWUP_SYSTEM_PROMPT = """You are an EXAP fire door assessment specialist.
Based on the current state of an assessment, generate targeted follow-up questions
to gather the specific information needed to complete the EXAP evaluation.

Prioritize questions about:
1. Missing dimensional data (height, width, thickness)
2. Fire rating if not specified
3. Intumescent seal specification (critical for all fire doors)
4. The specific modification being proposed (if unclear)
5. Evidence gaps identified by rule evaluation

Be concise and professional. Each question should target a specific parameter.
"""

FOLLOWUP_USER_TEMPLATE = """Generate follow-up questions for this assessment state:

Missing parameters: {missing_params}
Rules requiring evidence: {rules_needing_evidence}
Current baseline known: {baseline_known}
Current proposed known: {proposed_known}
Conversation so far: {conversation_summary}

Return JSON:
{{
    "questions": [
        {{
            "question": "the question text",
            "parameter_target": "which parameter this addresses",
            "reason": "why this info is needed for EXAP assessment",
            "options": ["optional", "predefined", "choices"]
        }}
    ]
}}

Generate 1-3 questions, most important first."""
