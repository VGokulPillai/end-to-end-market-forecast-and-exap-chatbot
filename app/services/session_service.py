"""Session service - manages assessment session lifecycle."""
from __future__ import annotations

import logging
import uuid
from datetime import datetime
from typing import Optional

from app.models.schemas import (
    AssessmentResult,
    DoorBaseline,
    DoorProposed,
    EvidenceItem,
    FollowUpQuestion,
    NumericalComparison,
    ParameterVerdict,
    SessionState,
    SessionStatus,
    Verdict,
)
from app.repositories.uc_repository import get_session, save_session

logger = logging.getLogger(__name__)

# In-memory session store (primary), UC as persistence backup
_sessions: dict[str, SessionState] = {}


def create_session() -> SessionState:
    """Create a new assessment session."""
    session_id = str(uuid.uuid4())
    session = SessionState(
        session_id=session_id,
        status=SessionStatus.IN_PROGRESS,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    _sessions[session_id] = session
    _persist_session(session)
    return session


def get_or_create_session(session_id: Optional[str] = None) -> SessionState:
    """Get existing session or create new one."""
    if session_id and session_id in _sessions:
        return _sessions[session_id]

    if session_id:
        # Try loading from UC
        try:
            data = get_session(session_id)
            if data:
                session = SessionState(**data)
                _sessions[session_id] = session
                return session
        except Exception:
            pass

    return create_session()


def update_session_parameters(
    session_id: str,
    baseline: Optional[DoorBaseline] = None,
    proposed: Optional[DoorProposed] = None,
    missing: Optional[list[str]] = None,
    follow_ups: Optional[list[FollowUpQuestion]] = None,
) -> SessionState:
    """Update session with extracted parameters."""
    session = _sessions.get(session_id)
    if not session:
        session = create_session()
        session.session_id = session_id
        _sessions[session_id] = session

    if baseline:
        session.baseline = baseline
    if proposed:
        session.proposed = proposed
    if missing is not None:
        session.missing_parameters = missing
    if follow_ups is not None:
        session.follow_ups = follow_ups

    session.updated_at = datetime.utcnow()
    if missing:
        session.status = SessionStatus.AWAITING_INFO
    else:
        session.status = SessionStatus.EVALUATING

    _persist_session(session)
    return session


def update_session_comparison(
    session_id: str,
    comparison: NumericalComparison,
) -> SessionState:
    """Update session with numerical comparison results."""
    session = _sessions.get(session_id)
    if not session:
        return create_session()

    session.comparison = comparison
    session.updated_at = datetime.utcnow()
    _persist_session(session)
    return session


def update_session_verdicts(
    session_id: str,
    verdicts: list[ParameterVerdict],
    overall: Verdict,
) -> SessionState:
    """Update session with evaluation verdicts."""
    session = _sessions.get(session_id)
    if not session:
        return create_session()

    session.verdicts = verdicts
    session.overall_verdict = overall
    session.updated_at = datetime.utcnow()
    _persist_session(session)
    return session


def update_session_evidence(
    session_id: str,
    evidence: list[EvidenceItem],
) -> SessionState:
    """Update session with found evidence."""
    session = _sessions.get(session_id)
    if not session:
        return create_session()

    session.evidence = evidence
    session.updated_at = datetime.utcnow()
    _persist_session(session)
    return session


def complete_session(session_id: str) -> SessionState:
    """Mark session as completed."""
    session = _sessions.get(session_id)
    if not session:
        return create_session()

    session.status = SessionStatus.COMPLETED
    session.updated_at = datetime.utcnow()
    _persist_session(session)
    return session


def add_conversation_message(session_id: str, role: str, content: str) -> None:
    """Add a message to session conversation history."""
    session = _sessions.get(session_id)
    if session:
        session.conversation_history.append({"role": role, "content": content})


def get_assessment_result(session_id: str) -> Optional[AssessmentResult]:
    """Build an AssessmentResult from the current session state."""
    session = _sessions.get(session_id)
    if not session:
        return None

    from app.config import DISCLAIMER
    return AssessmentResult(
        session_id=session_id,
        baseline=session.baseline,
        proposed=session.proposed,
        comparison=session.comparison,
        verdicts=session.verdicts,
        overall_verdict=session.overall_verdict,
        evidence=session.evidence,
        follow_ups=session.follow_ups,
        missing_parameters=session.missing_parameters,
        assumptions=[],
        limitations=["Assessment based on information provided - not all parameters may have been specified"],
        disclaimer=DISCLAIMER,
    )


def _persist_session(session: SessionState) -> None:
    """Persist session to UC (best-effort)."""
    try:
        save_session(session.session_id, session.model_dump(mode="json"))
    except Exception as e:
        logger.debug("Session persistence to UC failed (non-critical): %s", e)
