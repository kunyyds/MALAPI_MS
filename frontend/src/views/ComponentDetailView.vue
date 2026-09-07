<script setup lang="ts">
/**
 * 组件详情页
 */

import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useComponentStore } from '@/stores/component'
import { analyzeComponent } from '@/api/analysis'
import { ArrowLeft } from '@element-plus/icons-vue'
import CodeBlock from '@/components/CodeBlock.vue'
import type { ComponentAnalysis } from '@/types/analysis'

const route = useRoute()
const router = useRouter()
const componentStore = useComponentStore()

const loading = computed(() => componentStore.loading)
const component = computed(() => componentStore.component)
const codeExpanded = ref(true)
const analysisResult = ref<ComponentAnalysis | null>(null)
const isAnalyzing = ref(false)

function toggleCodeExpand() {
  codeExpanded.value = !codeExpanded.value
}

function handleTechniqueClick(techId: string) {
  router.push({ name: 'TechniqueDetail', params: { techId } })
}

function formatDate(dateStr: string | null): string {
  if (!dateStr) return 'N/A'
  return new Date(dateStr).toLocaleString('zh-CN')
}

async function handleAnalyze() {
  if (!component.value?.id || isAnalyzing.value) return
  
  isAnalyzing.value = true
  analysisResult.value = null
  
  try {
    const result = await analyzeComponent(component.value.id)
    analysisResult.value = result
  } catch (error) {
    console.error('分析失败:', error)
  } finally {
    isAnalyzing.value = false
  }
}

watch(
  () => route.params.id,
  (newId) => {
    if (newId) {
      componentStore.fetchComponent(Number(newId))
      analysisResult.value = null
    }
  },
  { immediate: true }
)
</script>

<template>
  <div class="component-detail">
    <div class="detail-header">
      <el-button @click="router.back()" :icon="ArrowLeft">返回</el-button>
      <h1 v-if="component">{{ component.alias }}</h1>
    </div>

    <el-skeleton v-if="loading" :rows="12" animated />

    <div v-else-if="component" class="detail-content">
      <el-descriptions :column="2" border class="info-section">
        <el-descriptions-item label="组件 ID">
          {{ component.id }}
        </el-descriptions-item>
        <el-descriptions-item label="Hash ID">
          <el-tag size="small">{{ component.hash_id }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="别名">
          {{ component.alias }}
        </el-descriptions-item>
        <el-descriptions-item label="根函数">
          {{ component.root_function || 'N/A' }}
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="component.status === 'ok' ? 'success' : 'danger'">
            {{ component.status }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="尝试次数">
          {{ component.tries }}
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDate(component.created_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="更新时间">
          {{ formatDate(component.updated_at) }}
        </el-descriptions-item>
        <el-descriptions-item v-if="component.summary" label="摘要" :span="2">
          {{ component.summary }}
        </el-descriptions-item>
      </el-descriptions>

      <el-card v-if="component.mapped_techniques.length > 0" class="techniques-card">
        <template #header>映射技术</template>
        <div class="mapped-techniques">
          <el-tag
            v-for="tech in component.mapped_techniques"
            :key="tech.technique_id"
            @click="handleTechniqueClick(tech.technique_id)"
            class="technique-tag"
          >
            {{ tech.technique_id }} {{ tech.technique_name }}
          </el-tag>
        </div>
      </el-card>

      <el-card v-if="component.cpp_code" class="code-card">
        <template #header>
          <div class="card-header">
            <span>C++ 代码</span>
            <div class="header-actions">
              <el-button size="small" @click="toggleCodeExpand">
                {{ codeExpanded ? '收起' : '展开' }}
              </el-button>
            </div>
          </div>
        </template>
        <CodeBlock 
          :code="component.cpp_code" 
          language="cpp" 
          :show-line-numbers="true"
          :analysis="analysisResult"
          :is-analyzing="isAnalyzing"
          @analyze="handleAnalyze"
        />
      </el-card>
    </div>
  </div>
</template>

<style scoped>
.component-detail {
  max-width: 1400px;
  margin: 0 auto;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.detail-header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
}

.detail-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.info-section {
  background: #fff;
}

.techniques-card,
.code-card {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.code-card :deep(.el-card__body) {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.mapped-techniques {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.technique-tag {
  cursor: pointer;
  transition: all 0.3s;
}

.technique-tag:hover {
  background: #66b1ff;
  border-color: #66b1ff;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .detail-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .detail-header h1 {
    font-size: 20px;
  }

  .card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .card-header .el-button {
    width: 100%;
  }
}
</style>
