CREATE TABLE attack_tactics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tactic_id VARCHAR(20) NOT NULL UNIQUE,           -- 战术ID (如: TA0001)
    tactic_name_en VARCHAR(255) NOT NULL,           -- 战术英文名称
    tactic_name_cn VARCHAR(255),                    -- 战术中文名称 (保留字段, 值为 NULL)
    description TEXT,                               -- 描述
    stix_id VARCHAR(100),                          -- STIX UUID
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE sqlite_sequence(name,seq);
CREATE INDEX ix_attack_tactics_tactic_id ON attack_tactics(tactic_id);
CREATE INDEX ix_attack_tactics_name_en ON attack_tactics(tactic_name_en);
CREATE TABLE attack_techniques (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    technique_id VARCHAR(20) NOT NULL UNIQUE,        -- 技术ID (如: T1059)
    technique_name VARCHAR(255) NOT NULL,            -- 技术名称
    is_sub_technique BOOLEAN DEFAULT 0,             -- 是否为子技术
    parent_technique_id VARCHAR(20),               -- 父技术ID (子技术专用)

    -- 基础描述
    description TEXT,                               -- 技术描述

    -- MITRE官方数据字段
    mitre_description TEXT,                         -- MITRE官方描述
    mitre_url VARCHAR(500),                         -- MITRE官方URL
    mitre_detection TEXT,                           -- MITRE检测建议
    mitre_mitigation TEXT,                          -- MITRE缓解措施
    mitre_data_sources TEXT,                        -- MITRE数据来源
    mitre_updated_at TIMESTAMP,                      -- MITRE数据更新时间

    -- STIX扩展字段
    stix_id VARCHAR(100),                           -- STIX UUID
    platforms VARCHAR(500),                         -- 支持平台 (逗号分隔)
    revoked BOOLEAN DEFAULT 0,                      -- 是否已撤销
    deprecated BOOLEAN DEFAULT 0,                   -- 是否已弃用

    -- 元数据
    data_source VARCHAR(50) DEFAULT 'stix_enterprise',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_attack_techniques_technique_id ON attack_techniques(technique_id);
CREATE INDEX ix_attack_techniques_parent_id ON attack_techniques(parent_technique_id);

CREATE TABLE attack_technique_tactics (
    technique_id VARCHAR(20) NOT NULL,              -- 技术ID
    tactic_id VARCHAR(20) NOT NULL,                 -- 战术ID
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (technique_id, tactic_id),

    -- 外键约束
    FOREIGN KEY(technique_id) REFERENCES attack_techniques(technique_id) ON DELETE CASCADE,
    FOREIGN KEY(tactic_id) REFERENCES attack_tactics(tactic_id) ON DELETE CASCADE
);
CREATE INDEX ix_attack_technique_tactics_technique_id ON attack_technique_tactics(technique_id);
CREATE INDEX ix_attack_technique_tactics_tactic_id ON attack_technique_tactics(tactic_id);
CREATE TABLE attack_mappings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    function_id INTEGER NOT NULL,                   -- 恶意软件函数ID
    technique_id VARCHAR(20) NOT NULL,              -- ATT&CK技术ID
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- 外键约束
    FOREIGN KEY(function_id) REFERENCES malapi_functions(id) ON DELETE CASCADE,
    FOREIGN KEY(technique_id) REFERENCES attack_techniques(technique_id) ON DELETE CASCADE,

    -- 唯一约束：一个函数不能重复映射同一个技术
    UNIQUE (function_id, technique_id)
);
CREATE INDEX idx_attck_mappings_function_id ON attck_mappings(function_id);
CREATE INDEX idx_attck_mappings_technique_id ON attck_mappings(technique_id);
CREATE INDEX idx_attck_mappings_func_tech ON attck_mappings(function_id, technique_id);
CREATE TABLE malapi_functions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hash_id VARCHAR(40) NOT NULL,                   -- 目录哈希ID
    alias VARCHAR(255) NOT NULL,                    -- 功能别名
    root_function VARCHAR(255),                     -- 原始函数名
    summary TEXT,                                   -- 功能描述
    cpp_code LONGTEXT,                             -- C++源代码
    cpp_filepath VARCHAR(500),                     -- C++文件路径
    manifest_json TEXT,                            -- 完整manifest内容 (JSON)
    tries INTEGER DEFAULT 1,                        -- 尝试次数
    status VARCHAR(20) DEFAULT 'ok',               -- 状态
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_malapi_functions_hash_id ON malapi_functions(hash_id);
CREATE INDEX ix_malapi_functions_alias ON malapi_functions(alias);

CREATE TABLE function_children (
	id INTEGER NOT NULL, 
	parent_function_id INTEGER NOT NULL, 
	child_function_name VARCHAR(255) NOT NULL, 
	child_alias VARCHAR(255), 
	child_description TEXT, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (id), 
	FOREIGN KEY(parent_function_id) REFERENCES malapi_functions (id) ON DELETE CASCADE
);
CREATE INDEX ix_function_children_child_function_name ON function_children (child_function_name);
CREATE INDEX ix_function_children_parent_function_id ON function_children (parent_function_id);
CREATE TABLE malapi_metadata (
	id INTEGER NOT NULL, 
	hash_id VARCHAR(40) NOT NULL, 
	source_hlil_path VARCHAR(500), 
	alias_map_json_path VARCHAR(500), 
	generated_cpp_path VARCHAR(500), 
	total_functions INTEGER, 
	processing_status VARCHAR(20), 
	error_message TEXT, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_malapi_metadata_processing_status ON malapi_metadata (processing_status);
CREATE UNIQUE INDEX ix_malapi_metadata_hash_id ON malapi_metadata (hash_id);
CREATE TABLE llm_analysis_cache (
	id INTEGER NOT NULL, 
	function_id INTEGER NOT NULL, 
	analysis_type VARCHAR(50) NOT NULL, 
	llm_model VARCHAR(100), 
	analysis_result TEXT, 
	confidence_score DECIMAL(3, 2), 
	token_usage INTEGER, 
	cost_usd DECIMAL(10, 4), 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP, 
	expires_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(function_id) REFERENCES malapi_functions (id) ON DELETE CASCADE
);
CREATE INDEX ix_llm_analysis_cache_llm_model ON llm_analysis_cache (llm_model);
CREATE INDEX ix_llm_analysis_cache_expires_at ON llm_analysis_cache (expires_at);
CREATE INDEX ix_llm_analysis_cache_function_id ON llm_analysis_cache (function_id);
CREATE TABLE attack_plan_history (
	id INTEGER NOT NULL, 
	plan_id VARCHAR(100) NOT NULL, 
	objective TEXT NOT NULL, 
	selected_techniques JSON, 
	constraints JSON, 
	environment TEXT, 
	plan_result JSON, 
	risk_assessment TEXT, 
	llm_model VARCHAR(100), 
	token_usage INTEGER, 
	cost_usd DECIMAL(10, 4), 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (id)
);
CREATE UNIQUE INDEX ix_attack_plan_history_plan_id ON attack_plan_history (plan_id);
CREATE INDEX ix_attack_plan_history_created_at ON attack_plan_history (created_at);
CREATE TABLE usage_statistics (
	id INTEGER NOT NULL, 
	date DATETIME NOT NULL, 
	total_requests INTEGER, 
	llm_requests INTEGER, 
	search_requests INTEGER, 
	total_tokens INTEGER, 
	total_cost DECIMAL(10, 4), 
	unique_users INTEGER, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (id)
);
CREATE UNIQUE INDEX ix_usage_statistics_date ON usage_statistics (date);
