"""Vector Search service wrapping Databricks Vector Search endpoints."""
from __future__ import annotations

import logging
from typing import Any, Optional

from app.config import (
    ENABLE_VECTOR_SEARCH,
    VS_ENDPOINT_NAME,
    VS_INDEX_EVIDENCE,
    VS_INDEX_RULES,
)

logger = logging.getLogger(__name__)


def _get_vs_client():
    """Get Databricks Vector Search client."""
    from databricks.sdk import WorkspaceClient
    w = WorkspaceClient()
    return w.vector_search


def search_rules_semantic(
    query: str,
    num_results: int = 5,
    filters: Optional[dict[str, Any]] = None,
) -> list[dict[str, Any]]:
    """Semantic search over the rules vector index.

    Returns matching rule rows ranked by relevance.
    """
    if not ENABLE_VECTOR_SEARCH:
        logger.debug("Vector search disabled, returning empty results")
        return []

    try:
        vs = _get_vs_client()
        index = vs.indexes.query_index(
            index_name=VS_INDEX_RULES,
            columns=["rule_id", "clause_ref", "category", "parameter", "description", "logic_type", "threshold_json"],
            query_text=query,
            num_results=num_results,
            filters_json=filters,
        )
        if index and index.result and index.result.data_array:
            columns = index.manifest.columns if index.manifest else []
            col_names = [c.name for c in columns] if columns else []
            results = []
            for row in index.result.data_array:
                row_dict = dict(zip(col_names, row)) if col_names else {}
                results.append(row_dict)
            return results
    except Exception as e:
        logger.warning("Vector search for rules failed: %s", e)

    return []


def search_evidence_semantic(
    query: str,
    num_results: int = 10,
    filters: Optional[dict[str, Any]] = None,
) -> list[dict[str, Any]]:
    """Semantic search over the evidence vector index.

    Returns matching evidence documents ranked by relevance.
    """
    if not ENABLE_VECTOR_SEARCH:
        logger.debug("Vector search disabled, returning empty results")
        return []

    try:
        vs = _get_vs_client()
        index = vs.indexes.query_index(
            index_name=VS_INDEX_EVIDENCE,
            columns=["evidence_id", "manufacturer", "product_name", "document_type", "title", "snippet", "url", "confidence"],
            query_text=query,
            num_results=num_results,
            filters_json=filters,
        )
        if index and index.result and index.result.data_array:
            columns = index.manifest.columns if index.manifest else []
            col_names = [c.name for c in columns] if columns else []
            results = []
            for row in index.result.data_array:
                row_dict = dict(zip(col_names, row)) if col_names else {}
                results.append(row_dict)
            return results
    except Exception as e:
        logger.warning("Vector search for evidence failed: %s", e)

    return []


def create_vector_search_endpoint() -> bool:
    """Create the vector search endpoint if it doesn't exist."""
    if not ENABLE_VECTOR_SEARCH:
        return False

    try:
        vs = _get_vs_client()
        vs.endpoints.create_endpoint(name=VS_ENDPOINT_NAME, endpoint_type="STANDARD")
        logger.info("Created vector search endpoint: %s", VS_ENDPOINT_NAME)
        return True
    except Exception as e:
        if "already exists" in str(e).lower():
            logger.info("Vector search endpoint already exists")
            return True
        logger.error("Failed to create VS endpoint: %s", e)
        return False
