/**
 * 组件状态管理
 */

import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getComponent, getComponentsByHash } from '@/api/component'
import type { ComponentDetail, ComponentsByHash } from '@/types/component'

export const useComponentStore = defineStore('component', () => {
  const component = ref<ComponentDetail | null>(null)
  const componentsByHash = ref<ComponentsByHash | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchComponent(id: number) {
    loading.value = true
    error.value = null
    try {
      component.value = await getComponent(id)
    } catch (e) {
      error.value = '获取组件详情失败'
      console.error(e)
    } finally {
      loading.value = false
    }
  }

  async function fetchComponentsByHash(hashValue: string) {
    loading.value = true
    error.value = null
    try {
      componentsByHash.value = await getComponentsByHash(hashValue)
    } catch (e) {
      error.value = '获取组件列表失败'
      console.error(e)
    } finally {
      loading.value = false
    }
  }

  function clearComponent() {
    component.value = null
    componentsByHash.value = null
    error.value = null
  }

  return {
    component,
    componentsByHash,
    loading,
    error,
    fetchComponent,
    fetchComponentsByHash,
    clearComponent
  }
})
