/**
 * 组件相关类型定义
 */

/**
 * 映射的技术信息
 */
export interface MappedTechnique {
  technique_id: string
  technique_name: string
}

/**
 * 组件详情
 */
export interface ComponentDetail {
  id: number
  hash_id: string
  alias: string
  root_function: string | null
  summary: string | null
  cpp_code: string | null
  cpp_filepath: string | null
  manifest_json: string | null
  tries: number
  status: string
  created_at: string | null
  updated_at: string | null
  mapped_techniques: MappedTechnique[]
}

/**
 * 根据 hash 获取的组件列表
 */
export interface ComponentsByHash {
  hash_id: string
  components: ComponentDetail[]
  total_count: number
}
