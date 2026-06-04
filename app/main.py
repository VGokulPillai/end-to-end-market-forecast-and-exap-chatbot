"""FastAPI application entry point."""
from __future__ import annotations

import importlib
import logging
import os
import sys
import types

# Bootstrap: ensure `from app.X import Y` works regardless of cwd.
# Databricks Apps runs `uvicorn main:app` from the source dir (no parent `app/` package).
# Local dev runs from the repo root with `app` as a real package.
_this_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.dirname(_this_dir)

for p in (_parent_dir, _this_dir):
    if p not in sys.path:
        sys.path.insert(0, p)

# If 'app' is not importable as a package (deployed context), make it one pointing here
if "app" not in sys.modules:
    _pkg = types.ModuleType("app")
    _pkg.__path__ = [_this_dir]
    _pkg.__package__ = "app"
    sys.modules["app"] = _pkg

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routes.assessment import router as assessment_router
from app.routes.chat import router as chat_router
from app.routes.decision_tree import router as decision_tree_router
from app.routes.evidence import router as evidence_router
from app.routes.health import router as health_router
from app.routes.market import router as market_router
from app.routes.pipeline import router as pipeline_router
from app.routes.report import router as report_router
from app.routes.rules_browser import router as rules_browser_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Multi-Domain Agent Platform",
    description="Multi-domain decision engine with Fire Assessment, HR, Quality, and Health & Safety agents",
    version="3.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health_router)
app.include_router(chat_router)
app.include_router(assessment_router)
app.include_router(evidence_router)
app.include_router(report_router)
app.include_router(rules_browser_router)
app.include_router(decision_tree_router)
app.include_router(market_router)
app.include_router(pipeline_router)


@app.on_event("startup")
async def startup_event():
    """Initialize UC tables on app startup."""
    try:
        from app.services.state_persistence_service import create_state_table
        create_state_table()
    except Exception as e:
        logger.warning("State table init skipped: %s", e)


# Serve frontend static files
frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend", "dist")
if os.path.isdir(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
