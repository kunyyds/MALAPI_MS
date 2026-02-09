/**
 * LLM 分析相关类型定义
 */

/**
 * LLM 分析结果
 */
export interface AnalysisResult {
  summary: string
  key_functions: string[]
  purpose: string
  security_notes: string
  explanation: string
}

/**
 * 分析元数据
 */
export interface AnalysisMetadata {
  model: string
  tokens_used: number
  timestamp: string
}

/**
 * 组件分析响应
 */
export interface ComponentAnalysis {
  component_id: number
  hash_id: string
  alias: string
  analysis: AnalysisResult
  metadata: AnalysisMetadata
}
