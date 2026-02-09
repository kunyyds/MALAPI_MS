/**
 * 矩阵状态管理
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getMatrix } from '@/api/matrix'
import type { MatrixResponse } from '@/types/matrix'

export const useMatrixStore = defineStore('matrix', () => {
  // 状态
  const matrix = ref<MatrixResponse>({})
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 计算属性
  const tactics = computed(() =>
    Object.entries(matrix.value).map(([id, tactic]) => ({
      id,
      ...tactic
    }))
  )

  const totalTechniques = computed(() => {
    let count = 0
    Object.values(matrix.value).forEach((tactic) => {
      count += tactic.techniques.length
      tactic.techniques.forEach((tech) => {
        count += tech.sub_techniques.length
      })
    })
    return count
  })

  const totalApis = computed(() => {
    let count = 0
    Object.values(matrix.value).forEach((tactic) => {
      tactic.techniques.forEach((tech) => {
        count += tech.api_count
        tech.sub_techniques.forEach((subTech) => {
          count += subTech.api_count
        })
      })
    })
    return count
  })

  // 方法
  async function fetchMatrix() {
    loading.value = true
    error.value = null
    try {
      matrix.value = await getMatrix()
    } catch (e) {
      error.value = '获取矩阵数据失败'
      console.error(e)
    } finally {
      loading.value = false
    }
  }

  return {
    matrix,
    loading,
    error,
    tactics,
    totalTechniques,
    totalApis,
    fetchMatrix
  }
})
