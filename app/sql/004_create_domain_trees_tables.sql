-- HR Decision Tree table (same schema as exap_decision_trees)
CREATE TABLE IF NOT EXISTS ${catalog}.${schema}.exap_hr_trees (
    node_id STRING NOT NULL,
    parent_node_id STRING,
    category STRING NOT NULL,
    bot_prompt STRING NOT NULL,
    node_type STRING NOT NULL,
    options_json STRING,
    value_config_json STRING,
    action_type STRING,
    next_nodes_json STRING,
    is_active BOOLEAN DEFAULT true,
    display_order INT DEFAULT 0
);

-- Quality Management Decision Tree table
CREATE TABLE IF NOT EXISTS ${catalog}.${schema}.exap_quality_trees (
    node_id STRING NOT NULL,
    parent_node_id STRING,
    category STRING NOT NULL,
    bot_prompt STRING NOT NULL,
    node_type STRING NOT NULL,
    options_json STRING,
    value_config_json STRING,
    action_type STRING,
    next_nodes_json STRING,
    is_active BOOLEAN DEFAULT true,
    display_order INT DEFAULT 0
);

-- Health & Safety Decision Tree table
CREATE TABLE IF NOT EXISTS ${catalog}.${schema}.exap_safety_trees (
    node_id STRING NOT NULL,
    parent_node_id STRING,
    category STRING NOT NULL,
    bot_prompt STRING NOT NULL,
    node_type STRING NOT NULL,
    options_json STRING,
    value_config_json STRING,
    action_type STRING,
    next_nodes_json STRING,
    is_active BOOLEAN DEFAULT true,
    display_order INT DEFAULT 0
);
