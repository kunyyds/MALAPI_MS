<script setup lang="ts">
/**
 * 矩阵视图页 - 按战术分组展示技术
 */

import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useMatrixStore } from '@/stores/matrix'

const router = useRouter()
const matrixStore = useMatrixStore()

const tactics = computed(() => matrixStore.tactics)
const loading = computed(() => matrixStore.loading)
const totalTechniques = computed(() => matrixStore.totalTechniques)
const totalApis = computed(() => matrixStore.totalApis)

onMounted(() => {
  matrixStore.fetchMatrix()
})

function handleTechniqueClick(techId: string) {
  router.push({ name: 'TechniqueDetail', params: { techId } })
}
</script>

<template>
  <div class="matrix-view">
    <el-skeleton v-if="loading" :rows="8" animated />
    <div v-else class="matrix-content">
      <div class="matrix-stats">
        <el-card class="stats-card">
          <div class="stat-item">
            <span class="stat-value">{{ totalTechniques }}</span>
            <span class="stat-label">技术总数</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ totalApis }}</span>
            <span class="stat-label">API 组件总数</span>
          </div>
        </el-card>
      </div>

      <el-collapse v-for="tactic in tactics" :key="tactic.id" class="tactic-collapse">
        <el-collapse-item :name="tactic.id">
          <template #title>
            <div class="tactic-title">
              <el-tag type="primary">{{ tactic.id }}</el-tag>
              <span class="tactic-name-cn">{{ tactic.tactic_name_cn }}</span>
              <span class="tactic-name-en">{{ tactic.tactic_name_en }}</span>
            </div>
          </template>

          <div class="technique-list">
            <div
              v-for="tech in tactic.techniques"
              :key="tech.id"
              class="technique-item"
              @click.stop="handleTechniqueClick(tech.id)"
            >
              <div class="technique-header">
                <el-tag>{{ tech.id }}</el-tag>
                <span class="technique-name">{{ tech.name }}</span>
                <el-badge :value="tech.api_count" :max="99" class="api-badge" />
              </div>
              <div v-if="tech.sub_techniques.length > 0" class="sub-techniques">
                <div
                  v-for="subTech in tech.sub_techniques"
                  :key="subTech.id"
                  class="sub-technique-item"
                  @click.stop="handleTechniqueClick(subTech.id)"
                >
                  <el-tag type="success" size="small">{{ subTech.id }}</el-tag>
                  <span>{{ subTech.name }}</span>
                  <el-badge :value="subTech.api_count" :max="99" />
                </div>
              </div>
            </div>
          </div>
        </el-collapse-item>
      </el-collapse>
    </div>
  </div>
</template>

<style scoped>
.matrix-view {
  max-width: 1400px;
  margin: 0 auto;
}

.matrix-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.matrix-stats {
  margin-bottom: 24px;
}

.stats-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.stat-item:first-child {
  margin-right: 32px;
}

.stat-value {
  font-size: 32px;
  font-weight: 600;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
}

.tactic-collapse {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.tactic-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.tactic-name-cn {
  font-weight: 600;
  font-size: 16px;
}

.tactic-name-en {
  color: #909399;
  font-size: 14px;
}

.technique-list {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.technique-item {
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.technique-item:hover {
  border-color: #409eff;
  background: #f5f7fa;
}

.technique-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.technique-name {
  flex: 1;
  font-weight: 500;
}

.api-badge {
  margin-left: auto;
}

.sub-techniques {
  margin-left: 32px;
  padding-left: 12px;
  border-left: 2px solid #e4e7ed;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sub-technique-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.sub-technique-item:hover {
  background: #f0f9ff;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .stat-item:first-child {
    margin-right: 0;
    margin-bottom: 16px;
  }

  .technique-header {
    flex-wrap: wrap;
  }

  .sub-techniques {
    margin-left: 0;
    border-left: none;
    margin-top: 8px;
  }
}
</style>
