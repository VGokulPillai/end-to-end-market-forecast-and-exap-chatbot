"""Unity Catalog SQL operations - generic executor and typed query helpers."""
from __future__ import annotations

import json
import logging
import time
from typing import Any, Optional

from app.config import CATALOG, SCHEMA, WAREHOUSE_ID

logger = logging.getLogger(__name__)


def _get_workspace_client():
    from databricks.sdk import WorkspaceClient
    return WorkspaceClient()


def execute_sql(sql: str, parameters: Optional[list[Any]] = None) -> list[dict[str, Any]]:
    """Execute SQL against the configured warehouse and return rows as dicts."""
    try:
        w = _get_workspace_client()
        result = w.statement_execution.execute_statement(
            statement=sql,
            warehouse_id=WAREHOUSE_ID,
            wait_timeout="50s",
        )
        if result.status and result.status.state and result.status.state.value == "FAILED":
            error_msg = result.status.error.message if result.status.error else "Unknown error"
            logger.error("SQL execution failed: %s", error_msg)
            return []

        if not result.manifest or not result.result:
            return []

        columns = [col.name for col in result.manifest.schema.columns]
        rows = []
        if result.result.data_array:
            for row_data in result.result.data_array:
                row_dict = {}
                for i, col_name in enumerate(columns):
                    row_dict[col_name] = row_data[i] if i < len(row_data) else None
                rows.append(row_dict)
        return rows
    except Exception as e:
        logger.error("SQL execution error: %s", e)
        return []


def get_rules(
    domain: str = "exap_fire_doors",
    category: Optional[str] = None,
    parameter: Optional[str] = None,
) -> list[dict[str, Any]]:
    """Retrieve rules from the rules table."""
    from app.config import TABLE_RULES
    conditions = [f"domain = '{domain}'"]
    if category:
        conditions.append(f"category = '{category}'")
    if parameter:
        conditions.append(f"parameter = '{parameter}'")
    where_clause = " AND ".join(conditions)
    sql = f"SELECT * FROM {TABLE_RULES} WHERE {where_clause}"
    return execute_sql(sql)


def get_products(manufacturer: Optional[str] = None, product_name: Optional[str] = None) -> list[dict[str, Any]]:
    """Retrieve products from the products table."""
    from app.config import TABLE_PRODUCTS
    conditions = ["1=1"]
    if manufacturer:
        conditions.append(f"LOWER(manufacturer) LIKE '%{manufacturer.lower()}%'")
    if product_name:
        conditions.append(f"LOWER(product_name) LIKE '%{product_name.lower()}%'")
    where_clause = " AND ".join(conditions)
    sql = f"SELECT * FROM {TABLE_PRODUCTS} WHERE {where_clause}"
    return execute_sql(sql)


def get_evidence(
    manufacturer: Optional[str] = None,
    product: Optional[str] = None,
    document_type: Optional[str] = None,
) -> list[dict[str, Any]]:
    """Retrieve test evidence from the evidence table."""
    from app.config import TABLE_EVIDENCE
    conditions = ["1=1"]
    if manufacturer:
        conditions.append(f"LOWER(manufacturer) LIKE '%{manufacturer.lower()}%'")
    if product:
        conditions.append(f"LOWER(product_name) LIKE '%{product.lower()}%'")
    if document_type:
        conditions.append(f"document_type = '{document_type}'")
    where_clause = " AND ".join(conditions)
    sql = f"SELECT * FROM {TABLE_EVIDENCE} WHERE {where_clause}"
    return execute_sql(sql)


def save_session(session_id: str, session_data: dict[str, Any]) -> bool:
    """Insert or update session in the sessions table."""
    from app.config import TABLE_SESSIONS
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    data_json = json.dumps(session_data).replace("'", "\\'")
    sql = f"""
    MERGE INTO {TABLE_SESSIONS} t
    USING (SELECT '{session_id}' AS session_id) s
    ON t.session_id = s.session_id
    WHEN MATCHED THEN UPDATE SET
        session_data = '{data_json}',
        updated_at = '{now}'
    WHEN NOT MATCHED THEN INSERT
        (session_id, session_data, status, created_at, updated_at)
    VALUES ('{session_id}', '{data_json}', 'IN_PROGRESS', '{now}', '{now}')
    """
    try:
        execute_sql(sql)
        return True
    except Exception as e:
        logger.error("Failed to save session: %s", e)
        return False


def get_session(session_id: str) -> Optional[dict[str, Any]]:
    """Retrieve a session by ID."""
    from app.config import TABLE_SESSIONS
    sql = f"SELECT * FROM {TABLE_SESSIONS} WHERE session_id = '{session_id}'"
    rows = execute_sql(sql)
    if rows:
        row = rows[0]
        if row.get("session_data"):
            try:
                return json.loads(row["session_data"])
            except json.JSONDecodeError:
                return row
    return None


def save_report(
    report_id: str,
    session_id: str,
    title: str,
    markdown_content: str,
    pdf_path: Optional[str] = None,
) -> bool:
    """Save a generated report."""
    from app.config import TABLE_REPORTS
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    content_escaped = markdown_content.replace("'", "\\'")
    title_escaped = title.replace("'", "\\'")
    pdf_val = f"'{pdf_path}'" if pdf_path else "NULL"
    sql = f"""
    INSERT INTO {TABLE_REPORTS}
        (report_id, session_id, title, markdown_content, pdf_path, generated_at)
    VALUES
        ('{report_id}', '{session_id}', '{title_escaped}', '{content_escaped}', {pdf_val}, '{now}')
    """
    try:
        execute_sql(sql)
        return True
    except Exception as e:
        logger.error("Failed to save report: %s", e)
        return False
