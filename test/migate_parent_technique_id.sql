-- 1. 创建一个临时的新表，结构与原表相同，但 parent_technique_id 改为 INTEGER 类型
CREATE TABLE attack_techniques_new (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  technique_id VARCHAR(20) NOT NULL UNIQUE,
  technique_name VARCHAR(255) NOT NULL,
  is_sub_technique BOOLEAN DEFAULT 0,
  -- 修改：parent_technique_id 现在是 INTEGER，外键指向本表的 id
  parent_technique_id INTEGER, -- 注意：去掉了 FOREIGN KEY 约束，稍后添加

  description TEXT,

  mitre_description TEXT,
  mitre_url VARCHAR(500),
  mitre_detection TEXT,
  mitre_mitigation TEXT,
  mitre_data_sources TEXT,
  mitre_updated_at TIMESTAMP,

  stix_id VARCHAR(100),
  platforms VARCHAR(500),
  revoked BOOLEAN DEFAULT 0,
  deprecated BOOLEAN DEFAULT 0,

  data_source VARCHAR(50) DEFAULT 'stix_enterprise',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. 从原表复制数据到新表，同时将 parent_technique_id 从字符串转换为对应的 id
INSERT INTO attack_techniques_new (
  id,
  technique_id,
  technique_name,
  is_sub_technique,
  parent_technique_id, -- 这里进行转换
  description,
  mitre_description,
  mitre_url,
  mitre_detection,
  mitre_mitigation,
  mitre_data_sources,
  mitre_updated_at,
  stix_id,
  platforms,
  revoked,
  deprecated,
  data_source,
  created_at,
  updated_at
)
SELECT
  old.id,
  old.technique_id,
  old.technique_name,
  old.is_sub_technique,
  -- 使用 LEFT JOIN 来查找 parent_technique_id 对应的 id
  -- 如果找不到匹配项，则 new_parent.id 为 NULL，从而 SELECT 结果也为 NULL
  new_parent.id AS parent_technique_id,
  old.description,
  old.mitre_description,
  old.mitre_url,
  old.mitre_detection,
  old.mitre_mitigation,
  old.mitre_data_sources,
  old.mitre_updated_at,
  old.stix_id,
  old.platforms,
  old.revoked,
  old.deprecated,
  old.data_source,
  old.created_at,
  old.updated_at
FROM attack_techniques AS old
LEFT JOIN attack_techniques AS new_parent ON old.parent_technique_id = new_parent.technique_id;

-- 3. 重命名原表
ALTER TABLE attack_techniques RENAME TO attack_techniques_old;



-- 4. (可选) 重新创建索引和外键约束
-- 如果原表有针对 parent_technique_id 的索引，需要在此处重新创建
-- CREATE INDEX idx_parent_tech_id ON attack_techniques(parent_technique_id);
-- 如果需要，可以在这里添加外键约束（虽然 SQLite 对外键约束的支持默认是关闭的）
-- ALTER TABLE attack_techniques ADD CONSTRAINT fk_parent_technique FOREIGN KEY (parent_technique_id) REFERENCES attack_techniques(id);

-- 5. 清理：删除旧的表
DROP TABLE attack_techniques_old;

-- 6. 将新表重命名并保持和其它表的依赖关系
ALTER TABLE attack_techniques_new RENAME TO attack_techniques_old;
ALTER TABLE attack_techniques_old RENAME TO attack_techniques;