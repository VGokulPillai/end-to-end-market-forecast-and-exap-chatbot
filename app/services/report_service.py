"""Report generation service - assembles EXAP assessment reports."""
from __future__ import annotations

import logging
import uuid
from datetime import datetime
from typing import Optional

from app.config import DISCLAIMER
from app.models.schemas import AssessmentResult, ReportResult, SessionState
from app.prompts.report_prompt import REPORT_SUMMARY_PROMPT, REPORT_USER_TEMPLATE
from app.repositories.uc_repository import save_report
from app.services.llm_service import call_llm
from app.services.session_service import get_assessment_result

logger = logging.getLogger(__name__)


def generate_report(session_id: str, include_pdf: bool = True) -> Optional[ReportResult]:
    """Generate a full EXAP assessment report for a session."""
    result = get_assessment_result(session_id)
    if not result:
        return None

    report_id = str(uuid.uuid4())

    # Generate markdown report via LLM
    markdown = _generate_markdown_report(result)

    # Generate PDF if requested
    pdf_path = None
    if include_pdf:
        from app.services.pdf_service import generate_pdf
        pdf_path = generate_pdf(report_id, markdown, result)

    report = ReportResult(
        report_id=report_id,
        session_id=session_id,
        title=f"EXAP Assessment Report - {session_id[:8]}",
        markdown_content=markdown,
        pdf_path=pdf_path,
        generated_at=datetime.utcnow(),
    )

    # Persist to UC
    save_report(
        report_id=report_id,
        session_id=session_id,
        title=report.title,
        markdown_content=markdown,
        pdf_path=pdf_path,
    )

    return report


def _generate_markdown_report(result: AssessmentResult) -> str:
    """Generate markdown report content using LLM for formatting."""
    baseline_summary = _format_baseline(result)
    proposed_summary = _format_proposed(result)
    comparison_summary = _format_comparison(result)
    verdicts_summary = _format_verdicts(result)
    evidence_summary = _format_evidence(result)

    user_prompt = REPORT_USER_TEMPLATE.format(
        session_id=result.session_id,
        date=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        baseline_summary=baseline_summary,
        proposed_summary=proposed_summary,
        comparison_summary=comparison_summary,
        verdicts_summary=verdicts_summary,
        evidence_summary=evidence_summary,
        overall_verdict=result.overall_verdict.value if result.overall_verdict else "NOT EVALUATED",
        missing_params=", ".join(result.missing_parameters) if result.missing_parameters else "None",
        disclaimer=DISCLAIMER,
    )

    markdown = call_llm(REPORT_SUMMARY_PROMPT, user_prompt)

    if not markdown:
        markdown = _fallback_markdown_report(result)

    return markdown


def _format_baseline(result: AssessmentResult) -> str:
    """Format baseline for report prompt."""
    if not result.baseline:
        return "Not specified"
    b = result.baseline
    lines = []
    if b.manufacturer:
        lines.append(f"Manufacturer: {b.manufacturer}")
    if b.product_name:
        lines.append(f"Product: {b.product_name}")
    if b.fire_rating_minutes:
        lines.append(f"Fire Rating: FD{b.fire_rating_minutes}")
    if b.height_mm:
        lines.append(f"Height: {b.height_mm}mm")
    if b.width_mm:
        lines.append(f"Width: {b.width_mm}mm")
    if b.thickness_mm:
        lines.append(f"Thickness: {b.thickness_mm}mm")
    if b.leaf_count:
        lines.append(f"Leaf Count: {b.leaf_count}")
    if b.core_material:
        lines.append(f"Core Material: {b.core_material}")
    return "\n".join(lines) if lines else "Minimal data provided"


def _format_proposed(result: AssessmentResult) -> str:
    """Format proposed modifications for report prompt."""
    if not result.proposed:
        return "Not specified"
    p = result.proposed
    lines = []
    if p.modification_description:
        lines.append(f"Description: {p.modification_description}")
    if p.height_mm:
        lines.append(f"Proposed Height: {p.height_mm}mm")
    if p.width_mm:
        lines.append(f"Proposed Width: {p.width_mm}mm")
    if p.thickness_mm:
        lines.append(f"Proposed Thickness: {p.thickness_mm}mm")
    if p.leaf_count:
        lines.append(f"Proposed Leaf Count: {p.leaf_count}")
    return "\n".join(lines) if lines else "Minimal data provided"


def _format_comparison(result: AssessmentResult) -> str:
    """Format numerical comparison for report prompt."""
    if not result.comparison:
        return "No comparison performed"
    c = result.comparison
    lines = []
    for d in c.deltas:
        sign = "+" if d.delta and d.delta > 0 else ""
        lines.append(
            f"{d.parameter}: {d.baseline_value} -> {d.proposed_value} ({sign}{d.delta}{d.unit})"
        )
    if c.area_baseline_m2 and c.area_proposed_m2:
        lines.append(f"Area: {c.area_baseline_m2}m² -> {c.area_proposed_m2}m² ({c.area_delta_percent:+.1f}%)")
    return "\n".join(lines) if lines else "No dimensional changes computed"


def _format_verdicts(result: AssessmentResult) -> str:
    """Format verdicts for report prompt."""
    if not result.verdicts:
        return "No rules evaluated"
    lines = []
    for v in result.verdicts:
        lines.append(f"- {v.parameter}: {v.verdict.value} ({', '.join(v.rule_refs)})")
        lines.append(f"  {v.explanation}")
    return "\n".join(lines)


def _format_evidence(result: AssessmentResult) -> str:
    """Format evidence for report prompt."""
    if not result.evidence:
        return "No evidence found"
    lines = []
    for e in result.evidence:
        lines.append(f"- [{e.confidence.value}] {e.title} ({e.source})")
        if e.url:
            lines.append(f"  URL: {e.url}")
    return "\n".join(lines)


def _fallback_markdown_report(result: AssessmentResult) -> str:
    """Generate a basic markdown report without LLM."""
    lines = [
        "# EXAP Fire Door Assessment Report",
        "",
        f"**Assessment Reference:** {result.session_id[:8]}",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
        f"**Overall Verdict:** {result.overall_verdict.value if result.overall_verdict else 'NOT EVALUATED'}",
        "",
        "## Baseline Configuration",
        _format_baseline(result),
        "",
        "## Proposed Modification",
        _format_proposed(result),
        "",
        "## Numerical Comparison",
        _format_comparison(result),
        "",
        "## Rule Evaluation",
        _format_verdicts(result),
        "",
        "## Evidence",
        _format_evidence(result),
        "",
        "## Disclaimer",
        DISCLAIMER,
    ]
    return "\n".join(lines)
