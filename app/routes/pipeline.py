"""Pipeline endpoints - Document extraction, gap analysis, and follow-up workflow."""
from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, File, Form, UploadFile

from app.services.file_parser_service import extract_text, extract_email_text
from app.services.extraction_agent_service import extract_from_documents, extract_from_reply
from app.services.gap_detection_service import detect_gaps, detect_gaps_after_reply
from app.services.email_draft_service import draft_follow_up_email
from app.services.pipeline_state_service import (
    create_case,
    get_case,
    add_document,
    update_extraction,
    update_gaps,
    add_follow_up_email,
    add_customer_reply,
    merge_new_fields,
    complete_case,
    list_cases,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/pipeline", tags=["pipeline"])


@router.post("/create")
async def create_pipeline_case(
    customer_name: str = "",
    project_name: str = "",
):
    """Create a new extraction pipeline case."""
    case = create_case(customer_name=customer_name, project_name=project_name)
    return {"case": case, "message": "Case created. Attach documents to proceed."}


@router.get("/cases")
async def get_all_cases():
    """List all pipeline cases."""
    return {"cases": list_cases()}


@router.get("/state/{case_id}")
async def get_pipeline_state(case_id: str):
    """Get current state of a pipeline case."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    open_gaps = [g for g in case.get("gaps", []) if g.get("status") != "resolved"]
    resolved_gaps = [g for g in case.get("gaps", []) if g.get("status") == "resolved"]

    return {
        "case": case,
        "summary": {
            "document_count": len(case.get("documents", [])),
            "fields_extracted": len(case.get("extracted_fields", [])),
            "open_gaps": len(open_gaps),
            "resolved_gaps": len(resolved_gaps),
            "follow_up_emails": len(case.get("follow_up_emails", [])),
            "replies_received": len(case.get("customer_replies", [])),
        },
    }


@router.post("/upload")
async def upload_document(
    case_id: str = Form(...),
    file: UploadFile = File(...),
):
    """Upload a document (PDF, DOCX, XLSX, image, etc.)."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    file_bytes = await file.read()
    filename = file.filename or "uploaded_file"

    raw_text = extract_text(file_bytes, filename)

    doc = add_document(
        case_id=case_id,
        filename=filename,
        raw_text=raw_text,
        source_type=_infer_source_type(filename),
    )

    return {
        "document": doc,
        "text_length": len(raw_text),
        "preview": raw_text[:300],
        "message": f"Document '{filename}' parsed successfully ({len(raw_text)} chars extracted).",
    }


@router.post("/paste-email")
async def paste_email(
    case_id: str = Form(""),
    subject: str = Form(""),
    body: str = Form(...),
):
    """Paste email text for extraction."""
    if not case_id:
        case_data = create_case()
        case_id = case_data["case_id"]

    raw_text = extract_email_text(subject, body)
    filename = subject[:50] if subject else "customer_email"

    doc = add_document(
        case_id=case_id,
        filename=filename,
        raw_text=raw_text,
        source_type="email",
    )

    return {
        "case_id": case_id,
        "document": doc,
        "text_length": len(raw_text),
        "message": "Email ingested. Run extraction to analyze.",
    }


@router.post("/extract/{case_id}")
async def run_extraction(case_id: str):
    """Run extraction agents on all documents in the case."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    documents = case.get("documents", [])
    if not documents:
        return {"error": "No documents attached. Upload documents first."}

    # Run extraction
    result = extract_from_documents(documents)
    extracted_fields = result["extracted_fields"]

    # Update state
    update_extraction(case_id, extracted_fields)

    # Run gap detection
    gaps = detect_gaps(extracted_fields)
    update_gaps(case_id, gaps)

    open_gaps = [g for g in gaps if g.get("status") != "resolved"]
    high_gaps = [g for g in open_gaps if g.get("priority") == "high"]

    return {
        "case_id": case_id,
        "status": "extracted",
        "fields_extracted": len(extracted_fields),
        "extracted_fields": extracted_fields,
        "gaps": gaps,
        "open_gap_count": len(open_gaps),
        "high_priority_gaps": len(high_gaps),
        "message": (
            f"Extracted {len(extracted_fields)} fields from {len(documents)} document(s). "
            f"Found {len(open_gaps)} gaps ({len(high_gaps)} high priority)."
        ),
        "can_proceed": len(high_gaps) == 0,
    }


@router.post("/draft-email/{case_id}")
async def generate_follow_up_email(case_id: str):
    """Draft a follow-up email to the customer requesting missing info."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    gaps = case.get("gaps", [])
    extracted_fields = case.get("extracted_fields", [])

    email = draft_follow_up_email(
        gaps=gaps,
        extracted_fields=extracted_fields,
        customer_name=case.get("customer_name", ""),
        project_reference=case.get("project_name", ""),
    )

    add_follow_up_email(case_id, email)

    return {
        "case_id": case_id,
        "email": email,
        "message": "Follow-up email drafted. Review and send to customer.",
    }


@router.post("/ingest-reply/{case_id}")
async def ingest_customer_reply(
    case_id: str,
    reply_text: str = Form(...),
):
    """Ingest customer reply and re-run extraction to fill gaps."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    # Store the reply
    add_customer_reply(case_id, reply_text)

    # Re-extract from the reply text targeting known gaps
    existing_fields = case.get("extracted_fields", [])
    existing_gaps = case.get("gaps", [])

    new_fields = extract_from_reply(reply_text, existing_fields, existing_gaps)

    # Update gaps
    all_fields = existing_fields + new_fields
    updated_gaps = detect_gaps_after_reply(existing_gaps, new_fields, all_fields)

    # Merge into case
    updated_case = merge_new_fields(case_id, new_fields, updated_gaps)

    open_gaps = [g for g in updated_gaps if g.get("status") != "resolved"]
    resolved = [g for g in updated_gaps if g.get("status") == "resolved"]

    return {
        "case_id": case_id,
        "new_fields_extracted": len(new_fields),
        "new_fields": new_fields,
        "gaps_resolved": len(resolved),
        "remaining_gaps": len(open_gaps),
        "updated_gaps": updated_gaps,
        "status": updated_case.get("status", ""),
        "message": (
            f"Reply processed. Extracted {len(new_fields)} new field(s), "
            f"resolved {len(resolved)} gap(s). {len(open_gaps)} remaining."
        ),
        "is_complete": updated_case.get("status") == "complete",
    }


@router.post("/complete/{case_id}")
async def mark_complete(case_id: str):
    """Mark case as complete and prepare for EXAP assessment."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    updated = complete_case(case_id)

    # Build assessment-ready data from extracted fields
    fields_map = {f["field_name"]: f["field_value"] for f in case.get("extracted_fields", []) if f.get("field_value")}

    assessment_ready = {
        "baseline": {
            "manufacturer": fields_map.get("manufacturer", ""),
            "fire_rating_minutes": _parse_rating(fields_map.get("fire_rating", "")),
            "height_mm": _parse_mm(fields_map.get("baseline_height_mm", "")),
            "width_mm": _parse_mm(fields_map.get("baseline_width_mm", "")),
            "thickness_mm": _parse_mm(fields_map.get("baseline_thickness_mm", "")),
            "leaf_count": 1 if "single" in fields_map.get("leaf_configuration", "").lower() else 2,
            "core_material": fields_map.get("core_material", ""),
            "intumescent_seal": fields_map.get("intumescent_seal", ""),
        },
        "proposed": {
            "height_mm": _parse_mm(fields_map.get("proposed_height_mm", "")),
            "width_mm": _parse_mm(fields_map.get("proposed_width_mm", "")),
            "thickness_mm": _parse_mm(fields_map.get("proposed_thickness_mm", "")),
            "modification_type": fields_map.get("proposed_modification", ""),
        },
    }

    return {
        "case_id": case_id,
        "status": "complete",
        "assessment_ready": assessment_ready,
        "message": "Case complete. Data ready for EXAP assessment via the decision tree.",
    }


def _infer_source_type(filename: str) -> str:
    """Infer document source type from filename."""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    type_map = {
        "pdf": "specification",
        "docx": "document",
        "doc": "document",
        "xlsx": "spreadsheet",
        "xls": "spreadsheet",
        "html": "web_page",
        "png": "image",
        "jpg": "image",
        "jpeg": "image",
        "txt": "text",
    }
    return type_map.get(ext, "document")


def _parse_rating(value: str) -> int:
    """Extract fire rating minutes from string like 'FD30'."""
    import re
    match = re.search(r"(\d+)", str(value))
    return int(match.group(1)) if match else 30


def _parse_mm(value: str) -> float | None:
    """Parse millimeter value from string."""
    import re
    if not value:
        return None
    match = re.search(r"([\d.]+)", str(value))
    return float(match.group(1)) if match else None
