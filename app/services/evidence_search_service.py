"""Evidence search service - UC evidence lookup + web search via Databricks AI."""
from __future__ import annotations

import logging
from typing import Optional

from app.config import ENABLE_WEB_SEARCH, TABLE_EVIDENCE
from app.models.schemas import EvidenceConfidence, EvidenceItem
from app.repositories.uc_repository import execute_sql, get_evidence
from app.services.vector_search_service import search_evidence_semantic

logger = logging.getLogger(__name__)


def search_evidence(
    query: Optional[str] = None,
    manufacturer: Optional[str] = None,
    product: Optional[str] = None,
    document_type: Optional[str] = None,
) -> list[EvidenceItem]:
    """Search for evidence across all available sources.

    Priority:
    1. UC evidence table (structured lookup)
    2. Vector search (semantic)
    3. Web search (if enabled)
    """
    results: list[EvidenceItem] = []

    # 1. UC table lookup
    uc_results = _search_uc_evidence(manufacturer, product, document_type)
    results.extend(uc_results)

    # 2. Vector search
    if query:
        vs_results = _search_vector_evidence(query, manufacturer)
        for item in vs_results:
            if not _is_duplicate(item, results):
                results.append(item)

    # 3. Web search
    if query and ENABLE_WEB_SEARCH:
        web_results = _search_web(query, manufacturer, product)
        results.extend(web_results)

    return results


def _search_uc_evidence(
    manufacturer: Optional[str] = None,
    product: Optional[str] = None,
    document_type: Optional[str] = None,
) -> list[EvidenceItem]:
    """Search the UC evidence table."""
    try:
        rows = get_evidence(manufacturer=manufacturer, product=product, document_type=document_type)
        items = []
        for row in rows:
            conf_str = row.get("confidence", "MEDIUM")
            try:
                confidence = EvidenceConfidence(conf_str)
            except ValueError:
                confidence = EvidenceConfidence.MEDIUM

            items.append(EvidenceItem(
                evidence_id=row.get("evidence_id"),
                source="unity_catalog",
                title=row.get("title", ""),
                url=row.get("url"),
                snippet=row.get("snippet", row.get("extracted_text", "")[:500]),
                confidence=confidence,
                manufacturer=row.get("manufacturer"),
                document_type=row.get("document_type"),
            ))
        return items
    except Exception as e:
        logger.warning("UC evidence search failed: %s", e)
        return []


def _search_vector_evidence(query: str, manufacturer: Optional[str] = None) -> list[EvidenceItem]:
    """Search evidence via vector search."""
    try:
        filters = None
        if manufacturer:
            filters = {"manufacturer": manufacturer}
        rows = search_evidence_semantic(query, num_results=5, filters=filters)
        items = []
        for row in rows:
            conf_str = row.get("confidence", "MEDIUM")
            try:
                confidence = EvidenceConfidence(conf_str)
            except ValueError:
                confidence = EvidenceConfidence.MEDIUM

            items.append(EvidenceItem(
                evidence_id=row.get("evidence_id"),
                source="vector_search",
                title=row.get("title", ""),
                url=row.get("url"),
                snippet=row.get("snippet", ""),
                confidence=confidence,
                relevance_score=row.get("score"),
                manufacturer=row.get("manufacturer"),
                document_type=row.get("document_type"),
            ))
        return items
    except Exception as e:
        logger.warning("Vector evidence search failed: %s", e)
        return []


def _search_web(
    query: str,
    manufacturer: Optional[str] = None,
    product: Optional[str] = None,
) -> list[EvidenceItem]:
    """Search the web for evidence using Databricks AI web search.

    Uses the ai_query function with web search tool if available.
    """
    try:
        search_query = f"EXAP fire door {query}"
        if manufacturer:
            search_query += f" {manufacturer}"
        if product:
            search_query += f" {product}"

        sql = f"""
        SELECT ai_query(
            'databricks-meta-llama-3-3-70b-instruct',
            'Find EXAP fire door test evidence and assessment reports for: {search_query.replace("'", "''")}. Return URLs and brief descriptions.',
            tools => ARRAY(NAMED_STRUCT('type', 'web_search'))
        ) as result
        """
        rows = execute_sql(sql)
        if rows and rows[0].get("result"):
            return [EvidenceItem(
                source="web_search",
                title="Web search results",
                snippet=str(rows[0]["result"])[:1000],
                confidence=EvidenceConfidence.LOW,
            )]
    except Exception as e:
        logger.warning("Web search failed: %s", e)

    return []


def _is_duplicate(item: EvidenceItem, existing: list[EvidenceItem]) -> bool:
    """Check if evidence item is a duplicate."""
    for e in existing:
        if item.evidence_id and e.evidence_id and item.evidence_id == e.evidence_id:
            return True
        if item.title and e.title and item.title == e.title and item.manufacturer == e.manufacturer:
            return True
    return False
