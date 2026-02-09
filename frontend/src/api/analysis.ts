/**
 * LLM 分析接口
 */

import apiClient from './client'
import type { ComponentAnalysis } from '@/types/analysis'

/**
 * 获取组件的 LLM 代码分析
 * @param id 组件 ID
 */
export const analyzeComponent = async (id: number): Promise<ComponentAnalysis> => {
  const { data } = await apiClient.get<ComponentAnalysis>(`/api/v1/components/${id}/analysis`)
  return data
}
