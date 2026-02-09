/**
 * 技术相关接口
 */

import apiClient from './client'
import type { TechniqueDetail } from '@/types/technique'

/**
 * 获取技术详情
 * @param techId 技术 ID (如 T1190)
 */
export const getTechnique = async (techId: string): Promise<TechniqueDetail> => {
  const { data } = await apiClient.get<TechniqueDetail>(`/api/v1/techniques/${techId}`)
  return data
}
