<script setup lang="ts">
/**
 * 搜索页
 */

import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Search } from '@element-plus/icons-vue'

const router = useRouter()
const searchTerm = ref('')
const searchType = ref<'technique' | 'component'>('technique')
const searching = ref(false)

// 模拟搜索结果（实际应从 API 获取）
const searchResults = computed<any>(() => {
  if (!searchTerm.value.trim()) {
    return { techniques: [], components: [] }
  }
  return { techniques: [], components: [] }
})

function handleSearch() {
  if (!searchTerm.value.trim()) {
    return
  }
  searching.value = true
  // TODO: 实现实际的搜索 API 调用
  setTimeout(() => {
    searching.value = false
  }, 500)
}

function handleTechniqueClick(techId: string) {
  router.push({ name: 'TechniqueDetail', params: { techId } })
}

function handleComponentClick(componentId: number) {
  router.push({ name: 'ComponentDetail', params: { id: componentId } })
}
</script>

<template>
  <div class="search-view">
    <el-card class="search-card">
      <div class="search-header">
        <el-radio-group v-model="searchType">
          <el-radio-button label="technique">搜索技术</el-radio-button>
          <el-radio-button label="component">搜索组件</el-radio-button>
        </el-radio-group>
        <el-input
          v-model="searchTerm"
          placeholder="请输入搜索关键词..."
          clearable
          @clear="searchTerm = ''"
          @keyup.enter="handleSearch"
        >
          <template #append>
            <el-button :icon="Search" @click="handleSearch" :loading="searching">搜索</el-button>
          </template>
        </el-input>
      </div>
    </el-card>

    <el-card v-if="searchTerm.trim()" class="results-card">
      <template #header>搜索结果</template>
      <el-empty v-if="searchResults.techniques.length === 0 && searchResults.components.length === 0" description="未找到相关结果" />
      <div v-else class="results-list">
        <div
          v-for="tech in searchResults.techniques"
          :key="tech.id"
          class="result-item"
          @click="handleTechniqueClick(tech.id)"
        >
          <el-tag>{{ tech.id }}</el-tag>
          <span class="result-title">{{ tech.name }}</span>
          <el-tag type="info" size="small">{{ tech.tactic }}</el-tag>
        </div>
        <div
          v-for="comp in searchResults.components"
          :key="comp.id"
          class="result-item"
          @click="handleComponentClick(comp.id)"
        >
          <span class="result-title">{{ comp.alias }}</span>
          <span class="result-summary">{{ comp.summary }}</span>
        </div>
      </div>
    </el-card>
  </div>
</template>

<style scoped>
.search-view {
  max-width: 1000px;
  margin: 0 auto;
}

.search-card,
.results-card {
  margin-bottom: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.search-header {
  display: flex;
  gap: 16px;
  align-items: center;
}

.search-header :deep(.el-input) {
  flex: 1;
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-item {
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.result-item:hover {
  border-color: #409eff;
  background: #f5f7fa;
}

.result-title {
  font-weight: 600;
  color: #303133;
  display: block;
  margin-bottom: 8px;
}

.result-summary {
  color: #606266;
  font-size: 14px;
  display: block;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .search-header {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
