"""Health and configuration endpoints."""
from __future__ import annotations

from fastapi import APIRouter

from app.config import ENABLE_VECTOR_SEARCH, ENABLE_WEB_SEARCH
from app.models.schemas import HealthResponse

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Application health check."""
    return HealthResponse(
        status="ok",
        version="2.0.0",
        features={
            "vector_search": ENABLE_VECTOR_SEARCH,
            "web_search": ENABLE_WEB_SEARCH,
            "pdf_export": True,
            "multi_parameter_assessment": True,
            "evidence_search": True,
        },
    )


@router.get("/config")
async def get_config():
    """Return public-facing configuration."""
    return {
        "app_name": "EXAP Assessment Platform",
        "version": "2.0.0",
        "capabilities": [
            "parameter_extraction",
            "numerical_comparison",
            "rule_evaluation",
            "evidence_search",
            "report_generation",
            "pdf_export",
        ],
        "verdicts": [
            "POSSIBLE",
            "NOT_POSSIBLE",
            "CONDITIONAL",
            "INSUFFICIENT_EVIDENCE",
            "NEEDS_LAB_ASSESSMENT",
        ],
    }


@router.get("/debug/llm")
async def debug_llm():
    """Debug LLM connectivity."""
    import os
    from app.config import DATABRICKS_HOST, MODEL_ENDPOINT

    result = {"host": DATABRICKS_HOST, "model": MODEL_ENDPOINT}
    result["has_env_token"] = bool(os.environ.get("DATABRICKS_TOKEN", ""))

    try:
        from app.services.llm_service import call_llm
        resp = call_llm("You are a test assistant.", "Say hello in one word.")
        result["llm_success"] = bool(resp)
        result["llm_response"] = resp[:50] if resp else "EMPTY"
    except Exception as e:
        result["llm_error"] = str(e)

    return result
