/**
 * 统计状态管理
 */

import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  getTechniqueDistribution,
  getTacticApiDistribution,
  type StatisticsResponse,
  type TacticApiDistribution,
} from '@/api/statistics'

export const useStatisticsStore = defineStore('statistics', () => {
  // 状态
  const techniqueDistribution = ref<StatisticsResponse | null>(null)
  const tacticApiDistribution = ref<TacticApiDistribution[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 方法
  async function fetchTechniqueDistribution() {
    loading.value = true
    error.value = null
    try {
      techniqueDistribution.value = await getTechniqueDistribution()
    } catch (e) {
      error.value = '获取技术分布统计失败'
      console.error(e)
    } finally {
      loading.value = false
    }
  }

  async function fetchTacticApiDistribution() {
    loading.value = true
    error.value = null
    try {
      tacticApiDistribution.value = await getTacticApiDistribution()
    } catch (e) {
      error.value = '获取战术 API 分布统计失败'
      console.error(e)
    } finally {
      loading.value = false
    }
  }

  async function fetchAll() {
    await Promise.all([
      fetchTechniqueDistribution(),
      fetchTacticApiDistribution(),
    ])
  }

  return {
    techniqueDistribution,
    tacticApiDistribution,
    loading,
    error,
    fetchTechniqueDistribution,
    fetchTacticApiDistribution,
    fetchAll,
  }
})