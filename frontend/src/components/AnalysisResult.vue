<script setup lang="ts">
/**
 * LLM 分析结果展示组件
 */

import type { ComponentAnalysis } from '@/types/analysis'

defineProps<{
  analysis: ComponentAnalysis['analysis']
}>()

function formatExplanation(text: string | null | undefined): string {
  if (!text) return '无'
  return text
    .replace(/\n/g, '<br>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
}
</script>

<template>
  <div class="analysis-result">
    <el-descriptions :column="1" border>
      <el-descriptions-item label="功能概述">
        {{ analysis.summary }}
      </el-descriptions-item>
      <el-descriptions-item label="主要用途">
        {{ analysis.purpose }}
      </el-descriptions-item>
      <el-descriptions-item label="关键函数">
        <el-tag v-for="func in analysis.key_functions" :key="func" size="small" class="function-tag">
          {{ func }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="安全注意事项">
        {{ analysis.security_notes || '无' }}
      </el-descriptions-item>
      <el-descriptions-item label="详细解释">
        <div class="explanation" v-html="formatExplanation(analysis.explanation)"></div>
      </el-descriptions-item>
    </el-descriptions>
  </div>
</template>

<style scoped>
.function-tag {
  margin-right: 8px;
}

.explanation {
  line-height: 1.8;
  color: #606266;
}

.explanation :deep(strong) {
  font-weight: 600;
  color: #303133;
}
</style>
