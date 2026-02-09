/**
 * 矩阵相关类型定义
 */

/**
 * 子技术数据
 */
export interface SubTechnique {
  id: string
  name: string
  api_count: number
}

/**
 * 技术数据
 */
export interface Technique {
  id: string
  name: string
  api_count: number
  sub_techniques: SubTechnique[]
}

/**
 * 战术数据
 */
export interface Tactic {
  tactic_name_en: string
  tactic_name_cn: string
  techniques: Technique[]
}

/**
 * 矩阵响应类型
 */
export type MatrixResponse = Record<string, Tactic>
