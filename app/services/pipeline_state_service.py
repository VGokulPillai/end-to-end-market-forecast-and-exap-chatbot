"""Pipeline State Service - Manage extraction pipeline cases.

Tracks the full lifecycle: create case → upload docs → extract → gaps → email → reply → complete.
Persists to UC table and provides in-memory caching.
"""
from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime
from typing import Any, Optional

logger = logging.getLogger(__name__)

_pipeline_cache: dict[str, dict] = {}

PIPELINE_STATUSES = [
    "created",
    "documents_attached",
    "extracting",
    "extracted",
    "gaps_identified",
    "email_drafted",
    "awaiting_reply",
    "reply_received",
    "complete",
]


def create_case(customer_name: str = "", project_name: str = "") -> dict:
    """Create a new extraction pipeline case."""
    case_id = str(uuid.uuid4())[:8]
    now = datetime.utcnow().isoformat()

    case = {
        "case_id": case_id,
        "customer_name": customer_name,
        "project_name": project_name,
        "status": "created",
        "documents": [],
        "extracted_fields": [],
        "gaps": [],
        "follow_up_emails": [],
        "customer_replies": [],
        "created_at": now,
        "updated_at": now,
    }

    _pipeline_cache[case_id] = case
    _persist_case(case)
    return case


def get_case(case_id: str) -> Optional[dict]:
    """Retrieve a case by ID."""
    if case_id in _pipeline_cache:
        return _pipeline_cache[case_id]
    return _load_case_from_uc(case_id)


def add_document(case_id: str, filename: str, raw_text: str, source_type: str) -> dict:
    """Add a parsed document to the case."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    doc = {
        "doc_id": str(uuid.uuid4())[:8],
        "filename": filename,
        "raw_text": raw_text,
        "source_type": source_type,
        "added_at": datetime.utcnow().isoformat(),
    }
    case["documents"].append(doc)
    case["status"] = "documents_attached"
    case["updated_at"] = datetime.utcnow().isoformat()

    _pipeline_cache[case_id] = case
    _persist_case(case)
    return doc


def update_extraction(case_id: str, extracted_fields: list[dict]) -> dict:
    """Update case with extraction results."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    case["extracted_fields"] = extracted_fields
    case["status"] = "extracted"
    case["updated_at"] = datetime.utcnow().isoformat()

    _pipeline_cache[case_id] = case
    _persist_case(case)
    return case


def update_gaps(case_id: str, gaps: list[dict]) -> dict:
    """Update case with gap analysis results."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    case["gaps"] = gaps
    case["status"] = "gaps_identified"
    case["updated_at"] = datetime.utcnow().isoformat()

    _pipeline_cache[case_id] = case
    _persist_case(case)
    return case


def add_follow_up_email(case_id: str, email: dict) -> dict:
    """Store a drafted follow-up email."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    email["drafted_at"] = datetime.utcnow().isoformat()
    case["follow_up_emails"].append(email)
    case["status"] = "email_drafted"
    case["updated_at"] = datetime.utcnow().isoformat()

    _pipeline_cache[case_id] = case
    _persist_case(case)
    return case


def add_customer_reply(case_id: str, reply_text: str) -> dict:
    """Add a customer reply to the case."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    reply = {
        "reply_id": str(uuid.uuid4())[:8],
        "text": reply_text,
        "received_at": datetime.utcnow().isoformat(),
    }
    case["customer_replies"].append(reply)
    case["status"] = "reply_received"
    case["updated_at"] = datetime.utcnow().isoformat()

    _pipeline_cache[case_id] = case
    _persist_case(case)
    return case


def merge_new_fields(case_id: str, new_fields: list[dict], updated_gaps: list[dict]) -> dict:
    """Merge newly extracted fields and update gaps after a reply."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    existing_names = {f["field_name"] for f in case["extracted_fields"]}
    for f in new_fields:
        if f["field_name"] in existing_names:
            case["extracted_fields"] = [
                ef for ef in case["extracted_fields"] if ef["field_name"] != f["field_name"]
            ]
        case["extracted_fields"].append(f)

    case["gaps"] = updated_gaps
    case["updated_at"] = datetime.utcnow().isoformat()

    open_gaps = [g for g in updated_gaps if g.get("status") != "resolved"]
    high_open = [g for g in open_gaps if g.get("priority") == "high"]
    if not high_open:
        case["status"] = "complete"
    else:
        case["status"] = "gaps_identified"

    _pipeline_cache[case_id] = case
    _persist_case(case)
    return case


def complete_case(case_id: str) -> dict:
    """Mark case as complete."""
    case = get_case(case_id)
    if not case:
        return {"error": f"Case {case_id} not found"}

    case["status"] = "complete"
    case["updated_at"] = datetime.utcnow().isoformat()

    _pipeline_cache[case_id] = case
    _persist_case(case)
    return case


def list_cases() -> list[dict]:
    """List all cases (summary only)."""
    cases = []
    for case in _pipeline_cache.values():
        cases.append({
            "case_id": case["case_id"],
            "customer_name": case.get("customer_name", ""),
            "project_name": case.get("project_name", ""),
            "status": case["status"],
            "document_count": len(case.get("documents", [])),
            "field_count": len(case.get("extracted_fields", [])),
            "gap_count": len([g for g in case.get("gaps", []) if g.get("status") != "resolved"]),
            "created_at": case.get("created_at", ""),
        })
    return cases


def _persist_case(case: dict) -> None:
    """Persist case to UC (non-blocking best-effort)."""
    try:
        from app.repositories.uc_repository import execute_sql
        from app.config import CATALOG, SCHEMA

        case_id = case["case_id"]
        customer = case.get("customer_name", "").replace("'", "''")
        project = case.get("project_name", "").replace("'", "''")
        status = case.get("status", "")
        docs_json = json.dumps(case.get("documents", []), default=str)[:8000].replace("'", "''")
        fields_json = json.dumps(case.get("extracted_fields", []), default=str)[:8000].replace("'", "''")
        gaps_json = json.dumps(case.get("gaps", []), default=str)[:8000].replace("'", "''")
        emails_json = json.dumps(case.get("follow_up_emails", []), default=str)[:4000].replace("'", "''")
        replies_json = json.dumps(case.get("customer_replies", []), default=str)[:4000].replace("'", "''")
        created = case.get("created_at", datetime.utcnow().isoformat())
        updated = case.get("updated_at", datetime.utcnow().isoformat())

        execute_sql(f"""
            CREATE TABLE IF NOT EXISTS {CATALOG}.{SCHEMA}.exap_extraction_pipeline (
                case_id STRING, customer_name STRING, project_name STRING,
                status STRING, documents_json STRING, extracted_fields_json STRING,
                gaps_json STRING, follow_up_emails_json STRING,
                customer_replies_json STRING, created_at STRING, updated_at STRING
            )
        """)

        execute_sql(f"""
            MERGE INTO {CATALOG}.{SCHEMA}.exap_extraction_pipeline AS t
            USING (SELECT '{case_id}' AS case_id) AS s
            ON t.case_id = s.case_id
            WHEN MATCHED THEN UPDATE SET
                status = '{status}', documents_json = '{docs_json}',
                extracted_fields_json = '{fields_json}', gaps_json = '{gaps_json}',
                follow_up_emails_json = '{emails_json}', customer_replies_json = '{replies_json}',
                updated_at = '{updated}'
            WHEN NOT MATCHED THEN INSERT VALUES (
                '{case_id}', '{customer}', '{project}', '{status}',
                '{docs_json}', '{fields_json}', '{gaps_json}',
                '{emails_json}', '{replies_json}', '{created}', '{updated}'
            )
        """)
    except Exception as e:
        logger.debug("Pipeline state persistence (non-critical): %s", e)


def _load_case_from_uc(case_id: str) -> Optional[dict]:
    """Load a case from UC table."""
    try:
        from app.repositories.uc_repository import execute_sql
        from app.config import CATALOG, SCHEMA

        rows = execute_sql(
            f"SELECT * FROM {CATALOG}.{SCHEMA}.exap_extraction_pipeline "
            f"WHERE case_id = '{case_id}' LIMIT 1"
        )
        if rows:
            row = rows[0]
            case = {
                "case_id": row.get("case_id", case_id),
                "customer_name": row.get("customer_name", ""),
                "project_name": row.get("project_name", ""),
                "status": row.get("status", "created"),
                "documents": json.loads(row.get("documents_json", "[]")),
                "extracted_fields": json.loads(row.get("extracted_fields_json", "[]")),
                "gaps": json.loads(row.get("gaps_json", "[]")),
                "follow_up_emails": json.loads(row.get("follow_up_emails_json", "[]")),
                "customer_replies": json.loads(row.get("customer_replies_json", "[]")),
                "created_at": row.get("created_at", ""),
                "updated_at": row.get("updated_at", ""),
            }
            _pipeline_cache[case_id] = case
            return case
    except Exception:
        pass
    return None
