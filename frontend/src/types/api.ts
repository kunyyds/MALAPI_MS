/**
 * API 通用类型定义
 */

/**
 * API 响应基础类型
 */
export interface ApiResponse<T> {
  success: boolean
  data?: T
  message?: string
  error?: string
}

/**
 * 分页响应
 */
export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

/**
 * 通用元数据
 */
export interface Metadata {
  timestamp: string
  version?: string
}
