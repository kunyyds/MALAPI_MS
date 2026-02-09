/**
 * 组件相关接口
 */

import apiClient from './client'
import type { ComponentDetail, ComponentsByHash } from '@/types/component'

/**
 * 获取组件详情
 * @param id 组件 ID
 */
export const getComponent = async (id: number): Promise<ComponentDetail> => {
  const { data } = await apiClient.get<ComponentDetail>(`/api/v1/components/${id}`)
  return data
}

/**
 * 根据 hash 获取组件列表
 * @param hashValue 组件的 hash 值
 */
export const getComponentsByHash = async (hashValue: string): Promise<ComponentsByHash> => {
  const { data } = await apiClient.get<ComponentsByHash>(`/api/v1/malware/${hashValue}`)
  return data
}
