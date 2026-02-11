<script setup lang="ts">
/**
 * 技术详情页
 */

import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useTechniqueStore } from '@/stores/technique'
import { ArrowLeft } from '@element-plus/icons-vue'
import { marked } from 'marked'

const route = useRoute()
const router = useRouter()
const techniqueStore = useTechniqueStore()

const loading = computed(() => techniqueStore.loading)
const technique = computed(() => techniqueStore.technique)

// 分页状态
const currentPage = ref(1)
const pageSize = 12

// 当前页的组件
const pagedComponents = computed(() => {
  if (!technique.value?.mapped_components) return []
  const start = (currentPage.value - 1) * pageSize
  const end = start + pageSize
  return technique.value.mapped_components.slice(start, end)
})

// 总页数
const totalPages = computed(() => {
  if (!technique.value?.mapped_components) return 0
  return Math.ceil(technique.value.total_component_count / pageSize)
})

// 分页控制函数
function goToPage(page: number) {
  // 保存当前滚动位置
  const techId = route.params.techId as string
  const key = `scroll_${techId}_${currentPage.value}`
  sessionStorage.setItem(key, window.scrollY.toString())

  // 更新页码
  currentPage.value = page

  // 使用 query 参数保存页码
  router.replace({
    name: 'TechniqueDetail',
    params: { techId: route.params.techId },
    query: { page: page.toString() }
  })
}

function changePage(delta: number) {
  const newPage = currentPage.value + delta
  if (newPage >= 1 && newPage <= totalPages.value) {
    goToPage(newPage)
  }
}

// 从 sessionStorage 恢复滚动位置
function restoreScrollPosition(techId: string, page: number) {
  const key = `scroll_${techId}_${page}`
  const saved = sessionStorage.getItem(key)
  if (saved) {
    // 使用 setTimeout 确保 DOM 完全渲染后再恢复位置
    setTimeout(() => {
      window.scrollTo({
        top: parseInt(saved),
        left: 0,
        behavior: 'instant'
      })
    }, 100)
  }
}

watch(
  () => route.params.techId,
  (newTechId) => {
    if (newTechId) {
      techniqueStore.fetchTechnique(newTechId as string)
      // 重置到第一页
      currentPage.value = 1
    }
  },
  { immediate: true }
)

// 监听页码变化，恢复滚动位置
watch(
  () => route.query.page,
  (newPage) => {
    if (newPage) {
      currentPage.value = parseInt(newPage as string)
      const techId = route.params.techId as string
      restoreScrollPosition(techId, currentPage.value)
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
  // return desc.replace(/\n/g, '<br>').replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
  return marked(desc) as string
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

        <div class="component-list">
          <div
            v-for="component in pagedComponents"
            :key="component.id"
            class="component-item"
            @click="handleComponentClick(component.id)"
          >
            <div class="component-card">
              <div class="component-header">
                <el-tag size="small">{{ component.source_technique_id }}</el-tag>
                <span class="component-alias">{{ component.alias }}</span>
              </div>
              <div class="component-summary">{{ component.summary }}</div>
            </div>
          </div>
        </div>

        <!-- 分页控件 -->
        <div v-if="totalPages > 1" class="pagination-container">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            :total="technique.total_component_count"
            :background="true"
            layout="prev, pager, next"
            @current-change="goToPage"
          />
        </div>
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

/* 组件列表 - 竖向列表布局 */
.component-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.component-item {
  width: 100%;
}

.component-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.3s;
  background: #fafbfc;
}

.component-card:hover {
  border-color: #409eff;
  background: #f5f7fa;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.15);
}

/* 组件头部 */
.component-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.component-alias {
  font-weight: 600;
  font-size: 16px;
  color: #303133;
  flex: 1;
}

.component-summary {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  display: -webkit-box;
  display: box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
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

/* 分页容器 */
.pagination-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 24px 0;
  margin-top: 16px;
  border-top: 1px solid #f0f0f0;
}
</style>
