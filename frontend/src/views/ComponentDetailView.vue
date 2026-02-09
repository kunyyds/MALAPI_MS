<script setup lang="ts">
/**
 * 组件详情页
 */

import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useComponentStore } from '@/stores/component'
import { analyzeComponent } from '@/api/analysis'
import { ElMessage } from 'element-plus'
import { ArrowLeft, ChatLineRound } from '@element-plus/icons-vue'
import CodeBlock from '@/components/CodeBlock.vue'
import AnalysisResult from '@/components/AnalysisResult.vue'

const route = useRoute()
const router = useRouter()
const componentStore = useComponentStore()

const loading = computed(() => componentStore.loading)
const component = computed(() => componentStore.component)
const analyzing = ref(false)
const analysis = ref<any>(null)

watch(
  () => route.params.id,
  (newId) => {
    if (newId) {
      componentStore.fetchComponent(Number(newId))
      analysis.value = null
    }
  },
  { immediate: true }
)

async function handleAnalyze() {
  if (!component.value) return

  analyzing.value = true
  try {
    analysis.value = await analyzeComponent(component.value.id)
    ElMessage.success('分析完成')
  } catch (error) {
    ElMessage.error('分析失败')
    console.error(error)
  } finally {
    analyzing.value = false
  }
}

function handleTechniqueClick(techId: string) {
  router.push({ name: 'TechniqueDetail', params: { techId } })
}

function formatDate(dateStr: string | null): string {
  if (!dateStr) return 'N/A'
  return new Date(dateStr).toLocaleString('zh-CN')
}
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
            <el-button type="primary" @click="handleAnalyze" :loading="analyzing" :icon="ChatLineRound">
              LLM 分析
            </el-button>
          </div>
        </template>
        <CodeBlock :code="component.cpp_code" language="cpp" />
      </el-card>

      <el-card v-if="analysis" class="analysis-card">
        <template #header>LLM 分析结果</template>
        <AnalysisResult :analysis="analysis" />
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
.code-card,
.analysis-card {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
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
