/**
 * 矩阵相关接口
 */

import apiClient from './client'
import type { MatrixResponse } from '@/types/matrix'

/**
 * 获取战术-技术映射矩阵
 */
export const getMatrix = async (): Promise<MatrixResponse> => {
  const { data } = await apiClient.get<MatrixResponse>('/api/v1/matrix')
  return data
}
