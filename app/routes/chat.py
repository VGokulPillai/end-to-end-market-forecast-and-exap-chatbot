"""Chat endpoints - LangGraph-powered conversation interface."""
from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, File, Form, UploadFile

from app.agent.graph import invoke_agent
from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    Intent,
)
from app.services.session_service import (
    add_conversation_message,
    get_or_create_session,
)
from app.services.state_persistence_service import (
    end_conversation,
    load_state,
    save_state,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


def _intent_from_state(state: dict) -> Intent:
    """Map graph intent string to the Intent enum for the API response."""
    intent_str = state.get("intent", "qa")
    mapping = {
        "assessment": Intent.FULL_ASSESSMENT,
        "follow_up": Intent.FOLLOW_UP_RESPONSE,
        "evidence": Intent.EVIDENCE_SEARCH,
        "report": Intent.REPORT_GENERATION,
        "qa": Intent.SIMPLE_QA,
        "greeting": Intent.SIMPLE_QA,
        "tree": Intent.FULL_ASSESSMENT,
        "handoff": Intent.SIMPLE_QA,
    }
    return mapping.get(intent_str, Intent.SIMPLE_QA)


@router.post("/message", response_model=ChatResponse)
async def chat_message(request: ChatRequest):
    """Process a chat message through the LangGraph agent."""
    session = get_or_create_session(request.session_id)
    session_id = session.session_id

    add_conversation_message(session_id, "user", request.message)

    # Retrieve existing state (in-memory cache → UC fallback)
    existing_state = load_state(session_id)

    # Invoke the LangGraph agent with optional domain
    result = invoke_agent(
        message=request.message,
        session_id=session_id,
        existing_state=existing_state,
        domain=request.domain,
    )

    # Persist state (in-memory cache + UC table)
    save_state(session_id, result)

    # Extract response
    response_text = result.get("response_text", "")
    intent = _intent_from_state(result)
    follow_ups_raw = result.get("follow_ups", [])
    assessment_snapshot_raw = result.get("assessment_snapshot")

    # Convert follow_ups from dicts to FollowUpQuestion objects if needed
    from app.models.schemas import AssessmentResult, FollowUpQuestion
    follow_ups = []
    for fq in (follow_ups_raw or []):
        if isinstance(fq, dict):
            try:
                follow_ups.append(FollowUpQuestion(**fq))
            except Exception:
                q = fq.get("question", "")
                if q:
                    follow_ups.append(FollowUpQuestion(question=q))
        elif isinstance(fq, FollowUpQuestion):
            follow_ups.append(fq)

    # Convert assessment_snapshot dict to AssessmentResult if present
    assessment_snapshot = None
    if assessment_snapshot_raw and isinstance(assessment_snapshot_raw, dict):
        try:
            assessment_snapshot_raw["session_id"] = session_id
            assessment_snapshot = AssessmentResult(**assessment_snapshot_raw)
        except Exception as e:
            logger.warning("Failed to build AssessmentResult: %s", e)

    add_conversation_message(session_id, "assistant", response_text)

    # Include tree session data in the response for frontend rendering
    tree_session = result.get("tree_session")

    response_data = ChatResponse(
        session_id=session_id,
        response=response_text,
        intent=intent,
        follow_ups=follow_ups,
        assessment_snapshot=assessment_snapshot,
    )

    # Attach extra fields for frontend (not in Pydantic model, sent via dict)
    resp_dict = response_data.model_dump()
    if tree_session:
        resp_dict["tree_session"] = tree_session
    resp_dict["active_domain"] = result.get("active_domain")
    resp_dict["handoff_domain"] = result.get("handoff_domain")

    from fastapi.responses import JSONResponse
    return JSONResponse(content=resp_dict)


@router.post("/start")
async def start_session():
    """Start a new assessment session."""
    session = get_or_create_session()
    return {
        "session_id": session.session_id,
        "message": (
            "Welcome to the EXAP Fire Door Assessment Platform. "
            "I can help you assess whether a proposed modification to a fire door "
            "is possible under EXAP extended application rules.\n\n"
            "You can:\n"
            "- Describe a door modification for full assessment\n"
            "- Ask questions about EXAP rules\n"
            "- Search for test evidence\n"
            "- Generate assessment reports\n\n"
            "How can I help you today?"
        ),
    }


@router.post("/session/{session_id}/end")
async def end_session(session_id: str):
    """End a conversation — persists final state and clears active session."""
    end_conversation(session_id)
    return {"status": "ended", "session_id": session_id}


@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """Clear session state entirely to start fresh."""
    end_conversation(session_id)
    return {"status": "cleared", "session_id": session_id}


@router.post("/upload")
async def chat_upload(file: UploadFile = File(...)):
    """Upload a file for extraction within the chat flow."""
    from app.services.file_parser_service import extract_text
    from app.services.extraction_agent_service import extract_from_documents
    from app.services.gap_detection_service import detect_gaps
    from app.services.pipeline_state_service import create_case, add_document, update_extraction, update_gaps

    file_bytes = await file.read()
    filename = file.filename or "uploaded_file"

    raw_text = extract_text(file_bytes, filename)

    case = create_case()
    case_id = case["case_id"]
    add_document(case_id, filename, raw_text, "upload")

    result = extract_from_documents([{"filename": filename, "raw_text": raw_text, "source_type": "upload"}])
    extracted = result["extracted_fields"]
    update_extraction(case_id, extracted)

    gaps = detect_gaps(extracted)
    update_gaps(case_id, gaps)

    open_gaps = [g for g in gaps if g.get("status") != "resolved"]

    return {
        "case_id": case_id,
        "filename": filename,
        "fields_extracted": len(extracted),
        "extracted_fields": extracted,
        "gaps": gaps,
        "open_gap_count": len(open_gaps),
        "text_preview": raw_text[:200],
    }
