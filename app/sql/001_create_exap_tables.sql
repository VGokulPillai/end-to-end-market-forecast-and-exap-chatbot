-- EXAP Assessment Platform - Unity Catalog Table DDL
-- All tables created under: serverless_stable_0esuib_catalog.warwick_quoting

-- 1. EXAP Rules Table
CREATE TABLE IF NOT EXISTS serverless_stable_0esuib_catalog.warwick_quoting.exap_rules (
    rule_id STRING NOT NULL,
    clause_ref STRING,
    domain STRING NOT NULL DEFAULT 'exap_fire_doors',
    category STRING NOT NULL,
    parameter STRING NOT NULL,
    description STRING NOT NULL,
    logic_type STRING,
    threshold_json STRING,
    requires_evidence BOOLEAN DEFAULT FALSE,
    source_standard STRING,
    notes STRING,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
USING DELTA
COMMENT 'EXAP fire door assessment rules with numeric thresholds and logic types';

-- 2. EXAP Products Table
CREATE TABLE IF NOT EXISTS serverless_stable_0esuib_catalog.warwick_quoting.exap_products (
    product_id STRING NOT NULL,
    manufacturer STRING NOT NULL,
    product_name STRING NOT NULL,
    product_range STRING,
    fire_rating STRING,
    fire_rating_minutes INT,
    baseline_height_mm DOUBLE,
    baseline_width_mm DOUBLE,
    baseline_thickness_mm DOUBLE,
    leaf_count INT,
    core_material STRING,
    facing_material STRING,
    intumescent_seal_spec STRING,
    test_reference STRING,
    certification_body STRING,
    exap_report_ref STRING,
    notes STRING,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
USING DELTA
COMMENT 'Known fire door products with baseline tested configurations';

-- 3. EXAP Test Evidence Table
CREATE TABLE IF NOT EXISTS serverless_stable_0esuib_catalog.warwick_quoting.exap_test_evidence (
    evidence_id STRING NOT NULL,
    manufacturer STRING,
    product_name STRING,
    document_type STRING NOT NULL,
    title STRING NOT NULL,
    url STRING,
    snippet STRING,
    extracted_text STRING,
    confidence STRING DEFAULT 'MEDIUM',
    source STRING,
    test_standard STRING,
    test_date STRING,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
USING DELTA
COMMENT 'Test evidence documents, EXAP reports, and certification data';

-- 4. Assessment Sessions Table
CREATE TABLE IF NOT EXISTS serverless_stable_0esuib_catalog.warwick_quoting.exap_assessment_sessions (
    session_id STRING NOT NULL,
    session_data STRING,
    status STRING DEFAULT 'IN_PROGRESS',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
USING DELTA
COMMENT 'Assessment session state and lifecycle tracking';

-- 5. Assessment Parameters Table
CREATE TABLE IF NOT EXISTS serverless_stable_0esuib_catalog.warwick_quoting.exap_assessment_parameters (
    id STRING NOT NULL,
    session_id STRING NOT NULL,
    parameter STRING NOT NULL,
    verdict STRING,
    rule_refs STRING,
    explanation STRING,
    baseline_value STRING,
    proposed_value STRING,
    delta DOUBLE,
    delta_percent DOUBLE,
    evidence_required BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
USING DELTA
COMMENT 'Per-parameter verdicts for each assessment session';

-- 6. Reports Table
CREATE TABLE IF NOT EXISTS serverless_stable_0esuib_catalog.warwick_quoting.exap_reports (
    report_id STRING NOT NULL,
    session_id STRING NOT NULL,
    title STRING,
    markdown_content STRING,
    pdf_path STRING,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
USING DELTA
COMMENT 'Generated EXAP assessment reports';
