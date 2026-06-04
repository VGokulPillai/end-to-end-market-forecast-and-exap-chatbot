"""Evidence search endpoints."""
from __future__ import annotations

from fastapi import APIRouter

from app.models.schemas import EvidenceSearchRequest, EvidenceSearchResponse
from app.services.evidence_search_service import search_evidence
from app.services.session_service import update_session_evidence

router = APIRouter(prefix="/api", tags=["evidence"])


@router.post("/search-evidence", response_model=EvidenceSearchResponse)
async def search_evidence_endpoint(request: EvidenceSearchRequest):
    """Search for test evidence across all available sources."""
    results = search_evidence(
        query=request.query,
        manufacturer=request.manufacturer,
        product=request.product,
    )

    if request.session_id:
        update_session_evidence(request.session_id, results)

    return EvidenceSearchResponse(results=results)
