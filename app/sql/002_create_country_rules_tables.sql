-- EXAP Assessment Platform - Country-specific Extended Application Rules
-- Schema: serverless_stable_0esuib_catalog.warwick_quoting

-- Country-wise EXAP/Extended Application Rules Table
CREATE TABLE IF NOT EXISTS serverless_stable_0esuib_catalog.warwick_quoting.exap_country_rules (
    rule_id STRING NOT NULL,
    country_code STRING NOT NULL,
    country_name STRING NOT NULL,
    region STRING,
    standard_ref STRING NOT NULL,
    product_category STRING NOT NULL,
    sub_category STRING,
    parameter STRING NOT NULL,
    description STRING NOT NULL,
    logic_type STRING,
    threshold_json STRING,
    applies_to STRING,
    requires_evidence BOOLEAN DEFAULT FALSE,
    mandatory BOOLEAN DEFAULT TRUE,
    effective_date STRING,
    notes STRING,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
USING DELTA
COMMENT 'Country-specific extended application (EXAP) rules for fire-rated construction products across Europe';

-- Standards Reference Table
CREATE TABLE IF NOT EXISTS serverless_stable_0esuib_catalog.warwick_quoting.exap_standards (
    standard_id STRING NOT NULL,
    standard_ref STRING NOT NULL,
    title STRING NOT NULL,
    country_code STRING,
    scope STRING,
    product_categories STRING,
    supersedes STRING,
    status STRING DEFAULT 'ACTIVE',
    publication_year INT,
    notes STRING,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
USING DELTA
COMMENT 'Reference table of all fire performance standards used in EXAP assessment';

-- Product Categories Reference
CREATE TABLE IF NOT EXISTS serverless_stable_0esuib_catalog.warwick_quoting.exap_product_categories (
    category_id STRING NOT NULL,
    category_name STRING NOT NULL,
    description STRING,
    applicable_standards STRING,
    parent_category STRING,
    icon STRING,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
USING DELTA
COMMENT 'Product categories for EXAP assessment (doors, partitions, ductwork, glazing, etc.)';
