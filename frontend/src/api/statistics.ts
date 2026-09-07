/**
 * 统计相关接口
 */

import apiClient from './client'

/**
 * 技术分布统计数据
 */
export interface TechniqueDistribution {
  technique_id: string
  technique_name: string
  mapping_count: number
  description?: string
}

export interface TacticDistribution {
  tactic_name: string
  count: number
}

export interface StatisticsResponse {
  total_mappings: number
  total_techniques: number
  technique_distribution: TechniqueDistribution[]
  tactic_distribution: TacticDistribution[]
  top_techniques: TechniqueDistribution[]
}

export interface TacticApiDistribution {
  tactic_id: string
  tactic_name_en: string
  tactic_name_cn: string
  api_count: number
  technique_count: number
}

/**
 * 获取技术标签分布统计
 */
export const getTechniqueDistribution = async (): Promise<StatisticsResponse> => {
  const { data } = await apiClient.get<StatisticsResponse>('/api/v1/statistics/technique-distribution')
  return data
}

/**
 * 获取每个战术下组件映射 API 的分布
 */
export const getTacticApiDistribution = async (): Promise<TacticApiDistribution[]> => {
  const { data } = await apiClient.get<TacticApiDistribution[]>('/api/v1/statistics/tactic-api-distribution')
  return data
}