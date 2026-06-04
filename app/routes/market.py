"""Market Intelligence API endpoints with concurrent execution + Knowledge Graph."""
from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Query, BackgroundTasks
from pydantic import BaseModel

from app.services.market_intelligence_service import (
    get_analysis,
    get_knowledge_graph,
    get_markets,
    search_market,
    start_analysis,
    start_intel_scan,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/market", tags=["market-intelligence"])


class AnalyzeRequest(BaseModel):
    market_id: str
    scope: str = "global"


class SearchRequest(BaseModel):
    query: str
    market_id: str = "aerospace"


class IntelScanRequest(BaseModel):
    scope: str = "element_warwick"


@router.get("/markets")
async def list_markets():
    """List all configured end markets."""
    return {"markets": get_markets()}


@router.post("/analyze")
async def analyze_market(request: AnalyzeRequest):
    """Trigger a full market analysis with concurrent multi-agent pipeline.
    Uses ThreadPoolExecutor for parallel Scout+News and Miner+Forecast phases.
    """
    result = start_analysis(request.market_id, request.scope)
    return result


@router.get("/results/{analysis_id}")
async def get_results(analysis_id: str):
    """Get analysis results by ID."""
    result = get_analysis(analysis_id)
    if not result:
        return {"error": "Analysis not found", "analysis_id": analysis_id}
    return result


@router.post("/search")
async def market_search(request: SearchRequest):
    """Run a targeted market search."""
    result = search_market(request.query, request.market_id)
    return result


@router.post("/intel-scan")
async def intel_scan(request: IntelScanRequest):
    """Run concurrent multi-market intelligence scan for Element Warwick.
    Scans all 6 markets in parallel using ThreadPoolExecutor.
    """
    result = start_intel_scan()
    return result


@router.get("/knowledge-graph")
async def knowledge_graph():
    """Return the current knowledge graph — nodes, edges, and metadata."""
    return get_knowledge_graph()
