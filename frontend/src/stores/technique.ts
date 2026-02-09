/**
 * 技术详情状态管理
 */

import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getTechnique } from '@/api/technique'
import type { TechniqueDetail } from '@/types/technique'

export const useTechniqueStore = defineStore('technique', () => {
  const technique = ref<TechniqueDetail | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchTechnique(techId: string) {
    loading.value = true
    error.value = null
    try {
      technique.value = await getTechnique(techId)
    } catch (e) {
      error.value = '获取技术详情失败'
      console.error(e)
    } finally {
      loading.value = false
    }
  }

  function clearTechnique() {
    technique.value = null
    error.value = null
  }

  return {
    technique,
    loading,
    error,
    fetchTechnique,
    clearTechnique
  }
})
