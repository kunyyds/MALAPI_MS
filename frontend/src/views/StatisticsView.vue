<script setup lang="ts">
/**
 * 统计视图页 - 展示组件映射的技术标签分布饼状图
 */

import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useStatisticsStore } from '@/stores/statistics'

const router = useRouter()
const statisticsStore = useStatisticsStore()

const loading = computed(() => statisticsStore.loading)
const error = computed(() => statisticsStore.error)
const stats = computed(() => statisticsStore.techniqueDistribution)

const totalMappings = computed(() => stats.value?.total_mappings || 0)
const totalTechniques = computed(() => stats.value?.total_techniques || 0)

// 计算饼状图扇区角度
const pieSectors = computed(() => {
  if (!stats.value || totalMappings.value === 0) return []
  const distribution = stats.value.technique_distribution.slice(0, 10)
  const top10Total = distribution.reduce((sum, item) => sum + item.mapping_count, 0)
  // 计算"其他"部分
  const otherCount = totalMappings.value - top10Total
  let currentAngle = 0
  const sectors = distribution.map((item, index) => {
    const percentage = (item.mapping_count / totalMappings.value) * 100
    const angle = (percentage / 100) * 360
    const sector = {
      ...item,
      percentage,
      startAngle: currentAngle,
      endAngle: currentAngle + angle,
      color: getChartColor(index),
    }
    currentAngle += angle
    return sector
  })
  // 添加"其他"扇区（如果存在）
  if (otherCount > 0) {
    const otherPercentage = (otherCount / totalMappings.value) * 100
    const otherAngle = (otherPercentage / 100) * 360
    sectors.push({
      technique_id: 'OTHER',
      technique_name: '其他',
      mapping_count: otherCount,
      percentage: otherPercentage,
      startAngle: currentAngle,
      endAngle: currentAngle + otherAngle,
      color: '#c0c0c0', // 灰色表示其他
    })
  }
  return sectors
})

// 计算战术分布扇区
const tacticPieSectors = computed(() => {
  if (!stats.value) return []
  const distribution = stats.value.tactic_distribution.slice(0, 8)
  const displayTotal = distribution.reduce((sum, item) => sum + item.count, 0)
  if (displayTotal === 0) return []
  // 计算"其他"部分（总映射 - 前8个战术的映射）
  const otherCount = totalMappings.value - displayTotal
  let currentAngle = 0
  const sectors = distribution.map((item, index) => {
    const percentage = (item.count / totalMappings.value) * 100
    const angle = (percentage / 100) * 360
    const sector = {
      ...item,
      percentage,
      startAngle: currentAngle,
      endAngle: currentAngle + angle,
      color: getTacticColor(index),
    }
    currentAngle += angle
    return sector
  })
  // 添加"其他"扇区（如果存在）
  if (otherCount > 0) {
    const otherPercentage = (otherCount / totalMappings.value) * 100
    const otherAngle = (otherPercentage / 100) * 360
    sectors.push({
      tactic_name: '其他',
      count: otherCount,
      percentage: otherPercentage,
      startAngle: currentAngle,
      endAngle: currentAngle + otherAngle,
      color: '#d3d3d3', // 浅灰色表示其他
    })
  }
  return sectors
})

// 预定义颜色
const chartColors = [
  '#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de',
  '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc', '#668ED6',
]

function getChartColor(index: number): string {
  return chartColors[index % chartColors.length] || '#5470c6'
}

const tacticColors = [
  '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
  '#DDA0DD', '#98D8C8', '#F7DC6F',
]

function getTacticColor(index: number): string {
  return tacticColors[index % tacticColors.length] || '#FF6B6B'
}

// 悬停状态
const hoveredSector = ref<number | null>(null)

// 生成 SVG 饼状图路径
// 使用标准 SVG arc 语法，确保扇区正确形成扇形
function describeArc(
  x: number,
  y: number,
  radius: number,
  startAngle: number,
  endAngle: number,
  innerRadius: number = 0
): string {
  // 将角度转换为弧度
  const toRadians = (deg: number) => (deg * Math.PI) / 180

  // 标准化角度，确保 startAngle < endAngle
  let normalizedStart = startAngle % 360
  let normalizedEnd = endAngle % 360

  // 确保 startAngle 到 endAngle 是顺时针方向（取较小的角度差）
  let angleDiff = normalizedEnd - normalizedStart
  if (angleDiff < 0) {
    angleDiff += 360
  }

  // 计算笛卡尔坐标（0度在顶部，顺时针）
  const startRad = toRadians(normalizedStart - 90)
  const endRad = toRadians(normalizedStart + angleDiff - 90)

  // 计算笛卡尔坐标
  const startX = x + radius * Math.cos(startRad)
  const startY = y + radius * Math.sin(startRad)
  const endX = x + radius * Math.cos(endRad)
  const endY = y + radius * Math.sin(endRad)

  // 计算内半径坐标
  const innerStartX = x + innerRadius * Math.cos(startRad)
  const innerStartY = y + innerRadius * Math.sin(startRad)
  const innerEndX = x + innerRadius * Math.cos(endRad)
  const innerEndY = y + innerRadius * Math.sin(endRad)

  // 判断是否使用大弧（超过180度）
  const largeArcFlag = angleDiff > 180 ? 1 : 0
  // 顺时针方向 sweep-flag = 1
  const sweepFlag = 1

  if (innerRadius === 0) {
    // 普通扇形：从圆心画线到起点，画弧到终点，闭合
    return [
      'M', x, y,
      'L', startX, startY,
      'A', radius, radius, 0, largeArcFlag, sweepFlag, endX, endY,
      'Z'
    ].join(' ')
  } else {
    // 环形扇形
    return [
      'M', innerStartX, innerStartY,
      'L', startX, startY,
      'A', radius, radius, 0, largeArcFlag, sweepFlag, endX, endY,
      'L', innerEndX, innerEndY,
      'A', innerRadius, innerRadius, 0, largeArcFlag, 0, innerStartX, innerStartY,
      'Z'
    ].join(' ')
  }
}

// 点击跳转到技术详情
function handleSectorClick(techId: string) {
  router.push({ name: 'TechniqueDetail', params: { techId } })
}

onMounted(() => {
  statisticsStore.fetchAll()
})
</script>

<template>
  <div class="statistics-view">
    <el-skeleton v-if="loading" :rows="8" animated />
    <div v-else-if="error" class="error-container">
      <el-alert type="error" :title="error" show-icon />
    </div>
    <div v-else class="statistics-content">
      <!-- 总览卡片 -->
      <div class="overview-cards">
        <el-card class="overview-card total-mappings">
          <div class="card-content">
            <div class="card-value">{{ totalMappings }}</div>
            <div class="card-label">总映射数</div>
          </div>
        </el-card>
        <el-card class="overview-card total-techniques">
          <div class="card-content">
            <div class="card-value">{{ totalTechniques }}</div>
            <div class="card-label">映射技术数</div>
          </div>
        </el-card>
        <el-card class="overview-card total-components">
          <div class="card-content">
            <div class="card-value">{{ stats?.top_techniques?.length || 0 }}</div>
            <div class="card-label">TOP 10 技术</div>
          </div>
        </el-card>
      </div>

      <!-- 饼状图区域 -->
      <div class="charts-container">
        <!-- 技术分布饼状图 -->
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>技术标签分布（TOP 10）</span>
              <span class="header-subtitle">按映射组件数量统计</span>
            </div>
          </template>
          <div class="chart-wrapper">
            <div class="pie-chart-container">
              <svg viewBox="0 0 400 400" class="pie-svg">
                <g transform="translate(200, 200)">
                  <path
                    v-for="(sector, index) in pieSectors"
                    :key="sector.technique_id"
                    :d="describeArc(0, 0, 150, sector.startAngle, sector.endAngle, 80)"
                    :fill="sector.color"
                    class="pie-sector"
                    :class="{ hovered: hoveredSector === index }"
                    @mouseenter="hoveredSector = index"
                    @mouseleave="hoveredSector = null"
                    @click="handleSectorClick(sector.technique_id)"
                  />
                </g>
              </svg>
              <!-- 中心文字 -->
              <div class="pie-center">
                <div class="center-value">{{ totalMappings }}</div>
                <div class="center-label">总映射</div>
              </div>
            </div>
            <!-- 图例 -->
            <div class="pie-legend">
              <div
                v-for="(sector, index) in pieSectors"
                :key="sector.technique_id"
                class="legend-item"
                :class="{ hovered: hoveredSector === index }"
                @mouseenter="hoveredSector = index"
                @mouseleave="hoveredSector = null"
                @click="handleSectorClick(sector.technique_id)"
              >
                <div class="legend-color" :style="{ background: sector.color }"></div>
                <div class="legend-text">
                  <span class="legend-name">{{ sector.technique_id }}</span>
                  <span class="legend-count">{{ sector.mapping_count }} ({{ sector.percentage.toFixed(1) }}%)</span>
                </div>
              </div>
            </div>
          </div>
        </el-card>

        <!-- 战术分布饼状图 -->
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>战术分布</span>
              <span class="header-subtitle">按战术分组统计映射数量</span>
            </div>
          </template>
          <div class="chart-wrapper">
            <div class="pie-chart-container">
              <svg viewBox="0 0 400 400" class="pie-svg">
                <g transform="translate(200, 200)">
                  <path
                    v-for="(sector, index) in tacticPieSectors"
                    :key="sector.tactic_name"
                    :d="describeArc(0, 0, 150, sector.startAngle, sector.endAngle, 80)"
                    :fill="sector.color"
                    class="pie-sector"
                    :class="{ hovered: hoveredSector === index }"
                    @mouseenter="hoveredSector = index"
                    @mouseleave="hoveredSector = null"
                  />
                </g>
              </svg>
              <div class="pie-center">
                <div class="center-value">{{ totalMappings }}</div>
                <div class="center-label">总映射</div>
              </div>
            </div>
            <div class="pie-legend">
              <div
                v-for="(sector, index) in tacticPieSectors"
                :key="sector.tactic_name"
                class="legend-item"
                :class="{ hovered: hoveredSector === index }"
                @mouseenter="hoveredSector = index"
                @mouseleave="hoveredSector = null"
              >
                <div class="legend-color" :style="{ background: sector.color }"></div>
                <div class="legend-text">
                  <span class="legend-name">{{ sector.tactic_name }}</span>
                  <span class="legend-count">{{ sector.count }} ({{ sector.percentage.toFixed(1) }}%)</span>
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </div>

      <!-- TOP 10 技术排行榜 -->
      <el-card class="ranking-card">
        <template #header>
          <div class="card-header">
            <span>映射数量 TOP 10 技术</span>
          </div>
        </template>
        <el-table :data="stats?.top_techniques || []" stripe style="width: 100%">
          <el-table-column type="index" label="#" width="60" />
          <el-table-column prop="technique_id" label="技术 ID" width="120">
            <template #default="{ row }">
              <el-tag type="primary">{{ row.technique_id }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="technique_name" label="技术名称" />
          <el-table-column prop="mapping_count" label="映射数量" width="120" sortable>
            <template #default="{ row }">
              <el-badge :value="row.mapping_count" type="success" />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button type="primary" link @click="handleSectorClick(row.technique_id)">
                查看详情
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
  </div>
</template>

<style scoped>
.statistics-view {
  margin: 0 auto;
  padding: 24px;
}

.statistics-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.error-container {
  padding: 24px;
}

/* 总览卡片 */
.overview-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.overview-card {
  border-radius: 12px;
  transition: transform 0.3s, box-shadow 0.3s;
}

.overview-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.total-mappings {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
}

.total-techniques {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: #fff;
  border: none;
}

.total-components {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: #fff;
  border: none;
}

.card-content {
  text-align: center;
  padding: 16px;
}

.card-value {
  font-size: 36px;
  font-weight: 700;
  line-height: 1;
}

.card-label {
  font-size: 14px;
  margin-top: 8px;
  opacity: 0.9;
}

/* 图表容器 */
.charts-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
  gap: 24px;
}

.chart-card {
  border-radius: 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-subtitle {
  font-size: 12px;
  color: #909399;
  font-weight: 400;
}

/* 饼状图 */
.chart-wrapper {
  display: flex;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}

.pie-chart-container {
  position: relative;
  width: 280px;
  height: 280px;
  flex-shrink: 0;
}

.pie-svg {
  width: 100%;
  height: 100%;
}

.pie-sector {
  cursor: pointer;
  transition: opacity 0.3s, transform 0.3s;
  transform-origin: center;
  opacity: 0.85;
}

.pie-sector:hover,
.pie-sector.hovered {
  opacity: 1;
  transform: scale(1.02);
}

.pie-center {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  background: #fff;
  border-radius: 50%;
  width: 100px;
  height: 100px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.center-value {
  font-size: 24px;
  font-weight: 700;
  color: #303133;
}

.center-label {
  font-size: 12px;
  color: #909399;
}

/* 图例 */
.pie-legend {
  flex: 1;
  min-width: 200px;
  max-height: 280px;
  overflow-y: auto;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.3s;
}

.legend-item:hover,
.legend-item.hovered {
  background: #f5f7fa;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 4px;
  flex-shrink: 0;
}

.legend-text {
  flex: 1;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.legend-name {
  font-size: 13px;
  color: #303133;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.legend-count {
  font-size: 12px;
  color: #909399;
  white-space: nowrap;
}

/* 排行榜卡片 */
.ranking-card {
  border-radius: 12px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .statistics-view {
    padding: 16px;
  }

  .charts-container {
    grid-template-columns: 1fr;
  }

  .chart-wrapper {
    flex-direction: column;
  }

  .pie-chart-container {
    width: 240px;
    height: 240px;
  }

  .pie-center {
    width: 80px;
    height: 80px;
  }

  .center-value {
    font-size: 20px;
  }

  .pie-legend {
    width: 100%;
    max-height: 200px;
  }

  .card-value {
    font-size: 28px;
  }
}
</style>