"""Report generation and download endpoints."""
from __future__ import annotations

import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.models.schemas import ReportRequest, ReportResponse
from app.services.report_service import generate_report
from app.services.session_service import get_assessment_result

router = APIRouter(prefix="/api", tags=["report"])


@router.post("/report", response_model=ReportResponse)
async def create_report(request: ReportRequest):
    """Generate a full EXAP assessment report."""
    result = get_assessment_result(request.session_id)
    if not result:
        raise HTTPException(status_code=404, detail="No assessment found for this session. Please complete a tree-based assessment first.")

    report = generate_report(request.session_id, include_pdf=request.include_pdf)
    if not report:
        raise HTTPException(status_code=500, detail="Report generation failed.")

    return ReportResponse(report=report)


@router.get("/report/{report_id}/download")
async def download_report_pdf(report_id: str):
    """Download the PDF version of a report."""
    import tempfile

    filename = f"exap_report_{report_id[:8]}.pdf"
    filepath = os.path.join(tempfile.gettempdir(), filename)

    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="PDF file not found. Generate the report first.")

    return FileResponse(
        filepath,
        media_type="application/pdf",
        filename=filename,
    )


@router.get("/report/{session_id}/markdown")
async def get_report_markdown(session_id: str):
    """Get the markdown version of the latest report for a session."""
    report = generate_report(session_id, include_pdf=False)
    if not report:
        raise HTTPException(status_code=404, detail="No report found for this session.")

    return {"markdown": report.markdown_content, "report_id": report.report_id}
