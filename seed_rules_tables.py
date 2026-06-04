"""
One-time script: Create the `rules` table in Unity Catalog and seed it
with data from the Python knowledge base files.

Run locally with: python seed_rules_tables.py
Requires DATABRICKS_HOST + auth configured (e.g. via profile).
"""
import sys, os, json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import StatementState

WAREHOUSE_ID = "59caace7d8cd24ea"
CATALOG = "serverless_stable_0esuib_catalog"
SCHEMA = "warwick_quoting"


def run_sql(w, sql):
    resp = w.statement_execution.execute_statement(
        warehouse_id=WAREHOUSE_ID, statement=sql, wait_timeout="50s"
    )
    if resp.status and resp.status.state == StatementState.SUCCEEDED:
        print(f"  OK: {sql[:80]}...")
        return True
    else:
        err = resp.status.error if resp.status else "unknown"
        print(f"  FAIL: {err}")
        print(f"  SQL: {sql[:120]}")
        return False


def main():
    w = WorkspaceClient(profile="fe-vm-serverless")

    # 0. Create schema if needed
    print("Ensuring schema exists...")
    run_sql(w, f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}")

    # 1. Create table
    print("Creating rules table...")
    create_sql = f"""
    CREATE TABLE IF NOT EXISTS {CATALOG}.{SCHEMA}.rules (
      domain STRING NOT NULL COMMENT 'Domain identifier (exap, medical)',
      table_section STRING NOT NULL COMMENT 'Section/table name',
      header STRING COMMENT 'Sub-section header',
      clause STRING NOT NULL COMMENT 'Clause reference number',
      clause_refs STRING COMMENT 'Comma-separated cross-referenced clauses',
      parameter STRING NOT NULL COMMENT 'Parameter being varied',
      variation STRING NOT NULL COMMENT 'Specific variation being assessed',
      possibility STRING NOT NULL COMMENT 'Whether the variation is possible and conditions',
      additional STRING COMMENT 'Additional testing or documentation requirements'
    ) COMMENT 'Structured rules knowledge base for multi-domain assistant'
    """
    if not run_sql(w, create_sql):
        print("Failed to create table, aborting.")
        return

    # 2. Clear existing data
    print("Clearing existing data...")
    run_sql(w, f"DELETE FROM {CATALOG}.{SCHEMA}.rules WHERE 1=1")

    # 3. Load EXAP rules
    print("Loading EXAP rules...")
    from agents.exap_rules_data import EXAP_RULES

    for rule in EXAP_RULES:
        clause_refs = ",".join(rule.get("clause_refs", []))
        vals = {
            "domain": "exap",
            "table_section": rule["table"],
            "header": rule.get("header", ""),
            "clause": rule["clause"],
            "clause_refs": clause_refs,
            "parameter": rule["parameter"],
            "variation": rule["variation"],
            "possibility": rule["possibility"].replace("'", "''"),
            "additional": (rule.get("additional") or "").replace("'", "''"),
        }
        insert_sql = f"""INSERT INTO {CATALOG}.{SCHEMA}.rules VALUES (
            '{vals["domain"]}',
            '{vals["table_section"]}',
            '{vals["header"]}',
            '{vals["clause"]}',
            '{vals["clause_refs"]}',
            '{vals["parameter"]}',
            '{vals["variation"].replace("'", "''")}',
            '{vals["possibility"]}',
            '{vals["additional"]}'
        )"""
        run_sql(w, insert_sql)

    # 4. Load Medical rules
    print("Loading Medical rules...")
    from agents.medical_rules_data import MEDICAL_RULES

    for rule in MEDICAL_RULES:
        clause_refs = ",".join(rule.get("clause_refs", []))
        vals = {
            "domain": "medical",
            "table_section": rule["table"],
            "header": rule.get("header", ""),
            "clause": rule["clause"],
            "clause_refs": clause_refs,
            "parameter": rule["parameter"],
            "variation": rule["variation"],
            "possibility": rule["possibility"].replace("'", "''"),
            "additional": (rule.get("additional") or "").replace("'", "''"),
        }
        insert_sql = f"""INSERT INTO {CATALOG}.{SCHEMA}.rules VALUES (
            '{vals["domain"]}',
            '{vals["table_section"]}',
            '{vals["header"]}',
            '{vals["clause"]}',
            '{vals["clause_refs"]}',
            '{vals["parameter"]}',
            '{vals["variation"].replace("'", "''")}',
            '{vals["possibility"]}',
            '{vals["additional"]}'
        )"""
        run_sql(w, insert_sql)

    # 5. Verify
    print("\nVerifying row counts...")
    resp = w.statement_execution.execute_statement(
        warehouse_id=WAREHOUSE_ID,
        statement=f"SELECT domain, COUNT(*) as cnt FROM {CATALOG}.{SCHEMA}.rules GROUP BY domain",
        wait_timeout="30s",
    )
    if resp.status and resp.status.state == StatementState.SUCCEEDED:
        if resp.result and resp.result.data_array:
            for row in resp.result.data_array:
                print(f"  {row[0]}: {row[1]} rules")
    print("\nDone!")


if __name__ == "__main__":
    main()
