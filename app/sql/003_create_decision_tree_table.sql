-- Decision Tree Nodes table for structured EXAP assessment flows
CREATE TABLE IF NOT EXISTS ${catalog}.${schema}.exap_decision_trees (
    node_id STRING NOT NULL,
    parent_node_id STRING,
    category STRING NOT NULL,
    bot_prompt STRING NOT NULL,
    node_type STRING NOT NULL,  -- 'root', 'option_select', 'value_entry', 'action'
    options_json STRING,        -- JSON array of option labels for option_select
    value_config_json STRING,   -- JSON: {"param": "height_mm", "label": "Height", "unit": "mm", "target": "baseline"}
    action_type STRING,         -- For action nodes: 'run_assessment', 'search_evidence', 'generate_report', 'end'
    next_nodes_json STRING,     -- JSON mapping: {"FD30": "DOOR_1.1", "FD60": "DOOR_1.1", "default": "DOOR_1.1"}
    is_active BOOLEAN DEFAULT true,
    display_order INT DEFAULT 0
);
