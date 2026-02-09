/**
 * 技术相关类型定义
 */

/**
 * 战术信息
 */
export interface TechniqueTactic {
  tactic_id: string
  tactic_name_en: string
}

/**
 * 映射组件
 */
export interface MappedComponent {
  id: number
  hash_id: string
  alias: string
  summary: string
  source_technique_id: string
}

/**
 * 子技术汇总
 */
export interface SubTechniqueSummary {
  technique_id: string
  technique_name: string
  component_count: number
}

/**
 * 技术详情
 */
export interface TechniqueDetail {
  technique_id: string
  technique_name: string
  is_sub_technique: boolean
  parent_technique_id: string | null
  description: string | null
  mitre_description: string | null
  mitre_url: string | null
  mitre_detection: string | null
  mitre_mitigation: string | null
  stix_id: string | null
  platforms: string | null
  tactics: TechniqueTactic[]
  mapped_components: MappedComponent[]
  total_component_count: number
  sub_techniques_summary: SubTechniqueSummary[] | null
}
