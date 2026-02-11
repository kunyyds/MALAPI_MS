<script setup lang="ts">
/**
 * 矩阵视图页 - 按战术分组展示技术（支持子技术展开/收起）
 */

import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowDown, ArrowRight } from '@element-plus/icons-vue'
import { useMatrixStore } from '@/stores/matrix'

const router = useRouter()
const matrixStore = useMatrixStore()

const tactics = computed(() => matrixStore.tactics)
const loading = computed(() => matrixStore.loading)
const totalTechniques = computed(() => matrixStore.totalTechniques)
const totalApis = computed(() => matrixStore.totalApis)

// 跟踪展开状态
// 使用 Map 存储每个技术的展开状态：key=techId, value=boolean
const expandState = ref<Map<string, boolean>>(new Map())

// 悬停时显示的技术 URL
const hoveredTechId = ref<string | null>(null)

// 获取技术的 URL
function getTechUrl(techId: string): string {
  return `/technique/${techId}`
}

// 根据战术 ID 生成头部颜色
function getTacticHeaderColor(tacticId: string): { bg: string; border: string } {
  // 预定义的颜色数组，确保明显差异
  const colors = [
    { start: [102, 126, 234], end: [118, 75, 162] },    // 蓝色系
    { start: [79, 172, 254], end: [57, 106, 252] },  // 青色系
    { start: [16, 185, 129], end: [38, 198, 218] },  // 绿色系
    { start: [255, 193, 7], end: [247, 150, 55] },  // 橙色系
    { start: [255, 87, 34], end: [255, 99, 71] },    // 橙红色系
    { start: [255, 0, 255], end: [188, 19, 254] },   // 紫色系
    { start: [255, 107, 107], end: [221, 44, 0] },   // 红色系
    { start: [41, 128, 185], end: [69, 161, 199] },  // 湖蓝色系
    { start: [245, 176, 65], end: [244, 164, 96] },  // 黄色系
    { start: [106, 90, 205], end: [119, 98, 186] },  // 深蓝色系
    { start: [190, 120, 110], end: [219, 158, 130] },  // 粉色系
  ]

  // 从战术 ID 中提取数字部分作为索引
  const match = tacticId.match(/\d+/)
  const index = match ? parseInt(match[0]) % colors.length : 0

  const color = colors[index] as { start: number[]; end: number[] }
  return {
    bg: `linear-gradient(135deg, rgb(${color.start.join(',')}) 0%, rgb(${color.end.join(',')}) 100%)`,
    border: `rgb(${color.end.join(',')})`
  }
}

function setExpanded(techId: string, expanded: boolean) {
  expandState.value.set(techId, expanded)
}

function isExpanded(techId: string): boolean {
  return expandState.value.get(techId) || false
}

onMounted(() => {
  matrixStore.fetchMatrix()
})

function handleTechniqueClick(techId: string) {
  router.push({ name: 'TechniqueDetail', params: { techId } })
}

function toggleTechniqueExpand(techId: string) {
  const current = expandState.value.get(techId) || false
  setExpanded(techId, !current)
}

function toggleTacticExpand(tacticId: string) {
  const tactic = tactics.value.find(t => t.id === tacticId)
  if (!tactic) return

  const allExpanded = tactic.techniques.every(tech =>
    !hasSubTechniques(tech) || isExpanded(tech.id)
  )

  // 展开/收起所有有子技术的技术
  tactic.techniques.forEach(tech => {
    if (hasSubTechniques(tech)) {
      setExpanded(tech.id, !allExpanded)
    }
  })
}

function hasSubTechniques(tech: any): boolean {
  return tech.sub_techniques && tech.sub_techniques.length > 0
}

function hasSubTechniquesInTactic(tactic: any): boolean {
  return tactic.techniques.some((tech: any) => hasSubTechniques(tech))
}

function isAllExpanded(tactic: any): boolean {
  return tactic.techniques.every((tech: any) =>
    !hasSubTechniques(tech) || isExpanded(tech.id)
  )
}

// 计算每个战术下所有技术的 API 总数
function getTacticApiCount(tactic: any): number {
  return tactic.techniques.reduce((sum: number, tech: any) => sum + (tech.api_count || 0), 0)
}

// function getSubTechniquesCount(tactic: any): number {
//   return tactic.techniques.reduce((sum: number, tech: any) => sum + (tech.sub_techniques?.length || 0), 0)
// }

// function getExpandedSubTechniquesCount(tactic: any): number {
//   return tactic.techniques.reduce((sum: number, tech: any) =>
//     sum + (isExpanded(tech.id) && tech.sub_techniques?.length || 0), 0
//   )
// }

// 全局统计
// const globalSubTechniquesCount = computed(() => {
//   return tactics.value.reduce((sum: number, tactic: any) => sum + getSubTechniquesCount(tactic), 0)
// })

// const globalExpandedSubTechniquesCount = computed(() => {
//   return tactics.value.reduce((sum: number, tactic: any) => sum + getExpandedSubTechniquesCount(tactic), 0)
// })
const filteredTactics = computed(() => {
  return tactics.value.filter(tactic => getTacticApiCount(tactic) > 0)
})
</script>

<template>
  <div class="matrix-view">
    <el-skeleton v-if="loading" :rows="8" animated />
    <div v-else class="matrix-content">
      <!-- 统计卡片 -->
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

      <!-- 战术列表 -->
      <div class="tactics-container">
        <div v-for="tactic in filteredTactics" :key="tactic.id" class="tactic-section">
          <!-- 战术标题 -->
          <div class="tactic-header">
            <div
              class="tactic-header-bg"
              :style="{ background: getTacticHeaderColor(tactic.id).bg }"
            ></div>
            <div class="tactic-info">
              <el-tag type="primary" size="large">{{ tactic.id }}</el-tag>
              <h2 class="tactic-title">{{ tactic.tactic_name_cn }}</h2>
              <span class="tactic-name-en">{{ tactic.tactic_name_en }}</span>
              <el-badge :value="getTacticApiCount(tactic)" :max="999" class="tactic-api-badge" />
            </div>
            <!-- <div class="tactic-actions">
              <el-button
                v-if="hasSubTechniquesInTactic(tactic)"
                size="small"
                :icon="isAllExpanded(tactic) ? ArrowDown : ArrowRight"
                @click="toggleTacticExpand(tactic.id)"
              >
                {{ isAllExpanded(tactic) ? '收起全部' : '展开全部' }}
              </el-button>
            </div> -->
          </div>

          <!-- 技术列表 -->
          <div class="technique-content">
            <div
              v-for="tech in tactic.techniques"
              :key="tech.id"
              class="technique-item"
            >
              <div
                class="technique-card"
                :class="{ 'expanded': isExpanded(tech.id) }"
                @click="handleTechniqueClick(tech.id)"
              >
                <!-- 技术头部 -->
                <div class="technique-main">
                  <div class="technique-header">
                    <span
                      class="technique-name"
                      @mouseenter="hoveredTechId = tech.id"
                      @mouseleave="hoveredTechId = null"
                    >{{ tech.name }}</span>
                    <el-badge v-if= "tech.api_count>0" :value="tech.api_count" :max="1000" class="api-count-badge" />
                    <div class="expand-icon">
                      <el-button
                        v-if="hasSubTechniques(tech)"
                        text
                        size="small"
                        circle
                        @click.stop="toggleTechniqueExpand(tech.id)"
                      >
                        <el-icon v-if="!isExpanded(tech.id)"><ArrowRight /></el-icon>
                        <el-icon v-else><ArrowDown /></el-icon>
                      </el-button>
                    </div>
                  </div>
                </div>

                <!-- 子技术列表（可展开/收起） -->
                <transition name="slide-down">
                  <div
                    v-if="hasSubTechniques(tech) && isExpanded(tech.id)"
                    class="sub-techniques"
                  >
                    <div class="sub-techniques-header">
                      <span>子技术</span>
                      <span class="sub-tech-count">({{ tech.sub_techniques.length }})</span>
                    </div>
                    <div
                      v-for="subTech in tech.sub_techniques"
                      :key="subTech.id"
                      class="sub-technique-item"
                    >
                      <div @click.stop="handleTechniqueClick(subTech.id)">
                        <el-tag type="success" size="small">{{ subTech.id }}</el-tag>
                        <span class="sub-tech-name">{{ subTech.name }}</span>
                        <el-badge v-if="subTech.api_count>0" :value="subTech.api_count" :max="99" />
                      </div>
                    </div>
                  </div>
                </transition>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 左下角 URL 提示 -->
      <transition name="fade">
        <div v-if="hoveredTechId" class="url-tooltip">
          <span class="tooltip-label">URL:</span>
          <span class="tooltip-url">{{ getTechUrl(hoveredTechId) }}</span>
        </div>
      </transition>
    </div>
  </div>
</template>

<style scoped>
.matrix-view {
  margin: 0 auto;
  padding: 24px;
}

.matrix-content {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

/* 统计卡片 */
.matrix-stats {
  margin-bottom: 24px;
}

.stats-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
  border-radius: 12px;
  padding: 24px 32px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.stat-value {
  font-size: 36px;
  font-weight: 700;
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
}

/* 战术区域 - 使用 auto-fit 自动调整列数和列宽，避免溢出 */
.tactics-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  /* gap: 16px; */
  align-items: stretch;
  gap: 16px 4px;
  
}

.tactic-section {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: box-shadow 0.3s;
  display: flex;
  flex-direction: column;
  height: 75vh;  /* 固定高度为屏幕的75% */
}

.tactic-section:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.tactic-header {
  position: relative;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 2px solid;
}

/* 战术头部彩色背景层 */
.tactic-header-bg {
  position: absolute;
  top: -12px;
  left: -12px;
  right: -12px;
  height: 100%;
  border-radius: 12px 12px 0 0;
  opacity: 0.15;
  z-index: 0;
}

.tactic-info {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px;
  width: 100%;
}

/* 中文名称独占一行 */
.tactic-title {
  width: 100%;
}

/* 战术 API 统计徽章 */
.tactic-api-badge {
  margin-left: auto;
}

.tactic-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.tactic-name-en {
  font-size: 14px;
  color: #909399;
  font-weight: 400;
}

.tactic-actions {
  position: relative;
  z-index: 1;
  display: flex;
  gap: 8px;
}

.tactic-actions .el-button {
  writing-mode: vertical-rl;
  text-orientation: mixed;
  height: auto;
  padding: 8px 12px;
}

/* 技术列表 */
.techniques-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 技术内容区域 - 支持等高布局 */
.technique-content {
  flex: 1;
  overflow-y: auto;
  min-height: 0;
}

.technique-item {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  background: #fff;
  transition: all 0.3s;
}

.technique-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.technique-card {
  cursor: pointer;
}

.technique-card.expanded {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.15);
  background: #f9f9ff;
}

/* 技术主内容 */
.technique-main {
  padding: 16px;
  background: #fafbfc;
  transition: background 0.3s;
}

.technique-card.expanded .technique-main {
  background: #f0f9ff;
}

.technique-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
  gap: 12px;
}

.technique-name {
  flex: 1;
  font-weight: 500;
  font-size: 15px;
  color: #303133;
}

.api-count-badge {
  margin-left: 8px;
}

.expand-icon {
  margin-left: auto;
}

/* 子技术容器 */
.sub-techniques {
  background: #f9f9f9;
  border-top: 1px solid #e4e7ed;
  padding: 0;
  overflow: hidden;
}

.sub-techniques-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f5f7fa;
  font-weight: 500;
  font-size: 13px;
  color: #606266;
}

.sub-tech-count {
  font-size: 12px;
  background: rgba(64, 158, 255, 0.1);
  padding: 2px 8px;
  border-radius: 10px;
  margin-left: 8px;
}

/* 子技术列表 */
.sub-techniques-list {
  max-height: 0;
  overflow: hidden;
  transition: max-height 0.3s ease-in-out;
}

.technique-card.expanded .sub-techniques-list {
  max-height: 1000px;
}

.sub-technique-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-bottom: 1px solid #e4e7ed;
  cursor: pointer;
  transition: all 0.2s;
}

.sub-technique-item:last-child {
  border-bottom: none;
}

.sub-technique-item:hover {
  background: #ffffff;
}

.sub-tech-name {
  flex: 1;
  font-weight: 500;
  font-size: 14px;
  color: #303133;
}

/* 展开/收起动画 */
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s ease-in-out;
  max-height: 1000px;
  overflow: hidden;
}

.slide-down-enter-from,
.slide-down-leave-to {
  max-height: 0;
  overflow: hidden;
}

/* 响应式设计 */

/* 超小屏幕 (<768px): 单列 */
@media (max-width: 767px) {
  .tactics-container {
    grid-template-columns: 1fr;
  }

  .matrix-view {
    padding: 16px;
  }

  .stats-card {
    flex-direction: row;
    padding: 16px;
  }

  .stat-item {
    gap: 4px;
  }

  .stat-item:first-child {
    margin-right: 16px;
  }

  .stat-value {
    font-size: 28px;
  }

  .stat-label {
    font-size: 12px;
  }

  .tactic-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
    padding-bottom: 12px;
  }

  .tactic-info {
    width: 100%;
  }

  .tactic-actions {
    width: 100%;
    justify-content: flex-start;
    gap: 8px;
  }

  /* 移动端恢复按钮横排显示 */
  .tactic-actions .el-button {
    writing-mode: horizontal-tb;
    padding: 8px 16px;
  }

  .technique-main {
    padding: 12px;
  }

  .expand-icon {
    margin-right: 0;
  }
}

/* URL 提示框 - 固定在左下角 */
.url-tooltip {
  position: fixed;
  bottom: 20px;
  left: 20px;
  background: rgba(0, 0, 0, 0.85);
  color: #fff;
  padding: 8px 16px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 9999;
  display: flex;
  align-items: center;
  gap: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(4px);
}

.tooltip-label {
  font-weight: 500;
  color: #909399;
}

.tooltip-url {
  font-family: 'Courier New', monospace;
  color: #409eff;
}

/* 淡入淡出动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
