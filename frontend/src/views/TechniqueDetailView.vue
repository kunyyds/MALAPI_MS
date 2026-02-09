<script setup lang="ts">
/**
 * 技术详情页
 */

import { computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useTechniqueStore } from '@/stores/technique'
import { ArrowLeft } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const techniqueStore = useTechniqueStore()

const loading = computed(() => techniqueStore.loading)
const technique = computed(() => techniqueStore.technique)

watch(
  () => route.params.techId,
  (newTechId) => {
    if (newTechId) {
      techniqueStore.fetchTechnique(newTechId as string)
    }
  },
  { immediate: true }
)

function handleComponentClick(componentId: number) {
  router.push({ name: 'ComponentDetail', params: { id: componentId } })
}

function handleTechniqueClick(techId: string) {
  router.push({ name: 'TechniqueDetail', params: { techId } })
}

function formatDescription(desc: string | null): string {
  if (!desc) return '暂无描述'
  return desc.replace(/\n/g, '<br>').replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
}
</script>

<template>
  <div class="technique-detail">
    <div class="detail-header">
      <el-button @click="router.back()" :icon="ArrowLeft">返回</el-button>
      <h1 v-if="technique">{{ technique.technique_name }}</h1>
    </div>

    <el-skeleton v-if="loading" :rows="15" animated />

    <div v-else-if="technique" class="detail-content">
      <el-descriptions :column="2" border class="info-section">
        <el-descriptions-item label="技术 ID">
          <el-tag>{{ technique.technique_id }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="子技术">
          <el-tag :type="technique.is_sub_technique ? 'success' : 'primary'">
            {{ technique.is_sub_technique ? '是' : '否' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item v-if="technique.parent_technique_id" label="父技术 ID">
          <el-tag type="info">{{ technique.parent_technique_id }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="关联战术">
          <el-tag
            v-for="tactic in technique.tactics"
            :key="tactic.tactic_id"
            @click="handleTechniqueClick(tactic.tactic_id)"
            class="tactic-tag"
          >
            {{ tactic.tactic_id }} {{ tactic.tactic_name_en }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item v-if="technique.stix_id" label="STIX ID" :span="2">
          {{ technique.stix_id }}
        </el-descriptions-item>
        <el-descriptions-item v-if="technique.platforms" label="支持平台" :span="2">
          {{ technique.platforms }}
        </el-descriptions-item>
      </el-descriptions>

      <el-card v-if="technique.description" class="description-card">
        <template #header>MITRE 技术信息描述</template>
        <div class="markdown-content" v-html="formatDescription(technique.description)" />
      </el-card>

      <el-card v-if="technique.mitre_detection" class="info-card">
        <template #header>检测方法</template>
        <div class="content-text">{{ technique.mitre_detection }}</div>
      </el-card>

      <el-card v-if="technique.mitre_mitigation" class="info-card">
        <template #header>缓解措施</template>
        <div class="content-text">{{ technique.mitre_mitigation }}</div>
      </el-card>

      <el-card v-if="technique.mapped_components.length > 0" class="components-card">
        <template #header>
          <div class="card-header">
            <span>映射组件 ({{ technique.total_component_count }}个)</span>
          </div>
        </template>
        <el-row :gutter="16">
          <el-col
            v-for="component in technique.mapped_components"
            :key="component.id"
            :xs="24"
            :sm="12"
            :md="8"
            :lg="6"
          >
            <div class="component-card" @click="handleComponentClick(component.id)">
              <el-tag size="small">{{ component.source_technique_id }}</el-tag>
              <div class="component-alias">{{ component.alias }}</div>
              <div class="component-summary">{{ component.summary }}</div>
            </div>
          </el-col>
        </el-row>
      </el-card>

      <el-card v-if="technique.sub_techniques_summary && technique.sub_techniques_summary.length > 0" class="sub-techniques-card">
        <template #header>子技术汇总</template>
        <el-collapse>
          <el-collapse-item
            v-for="subTech in technique.sub_techniques_summary"
            :key="subTech.technique_id"
            :name="subTech.technique_id"
          >
            <template #title>
              <div class="sub-tech-title" @click.stop="handleTechniqueClick(subTech.technique_id)">
                <el-tag>{{ subTech.technique_id }}</el-tag>
                <span>{{ subTech.technique_name }}</span>
                <el-badge :value="subTech.component_count" />
              </div>
            </template>
          </el-collapse-item>
        </el-collapse>
      </el-card>
    </div>
  </div>
</template>

<style scoped>
.technique-detail {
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

.tactic-tag {
  cursor: pointer;
  transition: all 0.3s;
}

.tactic-tag:hover {
  background: #66b1ff;
  border-color: #66b1ff;
}

.description-card,
.info-card,
.components-card,
.sub-techniques-card {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.markdown-content {
  line-height: 1.8;
  color: #606266;
}

.markdown-content :deep(strong) {
  color: #303133;
  font-weight: 600;
}

.content-text {
  line-height: 1.8;
  color: #606266;
}

.component-card {
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.component-card:hover {
  border-color: #409eff;
  background: #f5f7fa;
}

.component-alias {
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.component-summary {
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
}

.sub-tech-title {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
}

.sub-tech-title:hover {
  color: #409eff;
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
}
</style>
