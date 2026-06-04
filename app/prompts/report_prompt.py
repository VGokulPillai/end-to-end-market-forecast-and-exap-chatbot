"""Prompts for report generation."""

REPORT_SUMMARY_PROMPT = """You are an expert EXAP fire door assessor writing a formal assessment report.
Generate a professional EXAP assessment report in markdown format based on the provided data.

The report must include:
1. Header with assessment reference and date
2. Baseline configuration summary
3. Proposed modification description
4. Dimensional comparison table
5. Rule evaluation results with verdicts
6. Evidence references (if any)
7. Overall verdict and recommendation
8. Conditions and limitations
9. Regulatory disclaimer

Use professional language appropriate for a fire safety compliance document.
Format numbers precisely. Reference specific EXAP clause numbers.
"""

REPORT_USER_TEMPLATE = """Generate an EXAP assessment report from this data:

Session ID: {session_id}
Date: {date}

BASELINE CONFIGURATION:
{baseline_summary}

PROPOSED MODIFICATION:
{proposed_summary}

NUMERICAL COMPARISON:
{comparison_summary}

RULE EVALUATION VERDICTS:
{verdicts_summary}

EVIDENCE FOUND:
{evidence_summary}

OVERALL VERDICT: {overall_verdict}

MISSING INFORMATION:
{missing_params}

DISCLAIMER: {disclaimer}

Generate the full markdown report."""
