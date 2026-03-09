<script setup lang="ts">
/**
 * 代码块组件 - 带语法高亮、行号、展开/收起、复制和分析功能
 */

import { ref, computed, onMounted, watch, shallowRef } from 'vue'
import { ElMessage } from 'element-plus'
import { MagicStick } from '@element-plus/icons-vue'
import hljs from 'highlight.js'
import type { ComponentAnalysis } from '@/types/analysis'
import 'highlight.js/styles/atom-one-dark.css'

const props = defineProps<{
  code: string
  language?: string
  showLineNumbers?: boolean
  analysis?: ComponentAnalysis | null
  isAnalyzing?: boolean
}>()

const emit = defineEmits<{
  analyze: []
}>()

const codeRef = shallowRef<HTMLElement | null>(null)
const isExpanded = ref(true)

const totalLines = computed(() => {
  return props.code ? props.code.split('\n').length : 0
})

onMounted(() => {
  highlightCode()
})

watch(() => props.code, () => {
  highlightCode()
})

function highlightCode() {
  if (codeRef.value) {
    codeRef.value.textContent = props.code
    hljs.highlightElement(codeRef.value)
  }
}

function toggleExpand() {
  isExpanded.value = !isExpanded.value
}

async function copyCode() {
  try {
    await navigator.clipboard.writeText(props.code)
    ElMessage.success('代码已复制到剪贴板')
  } catch {
    ElMessage.error('复制失败')
  }
}

function handleAnalyze() {
  emit('analyze')
}
</script>

<template>
  <div class="code-block">
    <div class="code-header">
      <span class="language-tag">{{ language || 'cpp' }}</span>
      <div class="header-actions">
        <el-button 
          size="small" 
          type="primary"
          :loading="isAnalyzing"
          @click="handleAnalyze"
        >
          <el-icon v-if="!isAnalyzing" class="mr-1"><MagicStick /></el-icon>
          {{ isAnalyzing ? '分析中...' : 'AI 分析' }}
        </el-button>
        <el-button size="small" @click="toggleExpand">
          {{ isExpanded ? '收起' : '展开' }}
        </el-button>
        <el-button size="small" @click="copyCode">复制</el-button>
      </div>
    </div>

    <div v-if="analysis" class="analysis-result">
      <div class="analysis-header">
        <el-icon><MagicStick /></el-icon>
        <span>AI 分析结果</span>
        <el-tag size="small" type="info">{{ analysis.metadata.model }}</el-tag>
      </div>
      
      <div class="analysis-content">
        <div class="analysis-section">
          <div class="section-label">概述</div>
          <div class="section-value">{{ analysis.analysis.summary }}</div>
        </div>

        <div v-if="analysis.analysis.key_functions?.length" class="analysis-section">
          <div class="section-label">关键函数</div>
          <div class="section-tags">
            <el-tag 
              v-for="func in analysis.analysis.key_functions" 
              :key="func" 
              size="small" 
              type="info"
            >
              {{ func }}
            </el-tag>
          </div>
        </div>

        <div class="analysis-section">
          <div class="section-label">主要用途</div>
          <div class="section-value">{{ analysis.analysis.purpose }}</div>
        </div>

        <div v-if="analysis.analysis.security_notes" class="analysis-section">
          <div class="section-label">安全注意</div>
          <div class="section-value security">{{ analysis.analysis.security_notes }}</div>
        </div>

        <div class="analysis-section">
          <div class="section-label">详细解释</div>
          <div class="section-value">{{ analysis.analysis.explanation }}</div>
        </div>

        <div class="analysis-meta">
          <span>消耗 Token: {{ analysis.metadata.tokens_used }}</span>
          <span>时间: {{ new Date(analysis.metadata.timestamp).toLocaleString('zh-CN') }}</span>
        </div>
      </div>
    </div>

    <div class="code-content" :class="{ 'collapsed': !isExpanded }">
      <div v-if="showLineNumbers !== false" class="line-numbers">
        <span v-for="line in totalLines" :key="line" class="line-number">{{ line }}</span>
      </div>
      <pre :class="{ 'expanded': isExpanded, 'collapsed': !isExpanded }"><code ref="codeRef" class="hljs language-cpp">{{ code }}</code></pre>
    </div>
  </div>
</template>

<style scoped>
.code-block {
  background: #1e1e1e;
  border-radius: 8px;
  overflow: hidden;
  margin: 16px 0;
}

.code-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 16px;
  background: #2d2d2d;
  border-bottom: 1px solid #404040;
}

.language-tag {
  font-size: 12px;
  color: #888;
  font-family: 'Courier New', monospace;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.mr-1 {
  margin-right: 4px;
}

.analysis-result {
  background: #1a1a2e;
  border-bottom: 1px solid #404040;
  padding: 16px;
}

.analysis-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  color: #7aa2f7;
  font-weight: 600;
}

.analysis-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.analysis-section {
  background: #242438;
  padding: 12px;
  border-radius: 6px;
}

.section-label {
  font-size: 12px;
  color: #9aa5ce;
  margin-bottom: 6px;
  font-weight: 500;
}

.section-value {
  color: #c0caf5;
  font-size: 14px;
  line-height: 1.6;
}

.section-value.security {
  color: #f7768e;
}

.section-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.analysis-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #565f89;
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #363649;
}

.code-content {
  display: flex;
  width: 100%;
  overflow: hidden;
}

.code-content.collapsed {
  max-height: 300px;
  overflow-y: auto;
}

.line-numbers {
  flex-shrink: 0;
  background: #2d2d2d;
  border-right: 1px solid #404040;
  padding: 16px 12px;
  user-select: none;
  text-align: right;
  line-height: 1.6;
  font-family: 'Fira Code', 'Consolas', 'Monaco', monospace;
  font-size: 14px;
  min-width: 50px;
  overflow: hidden;
}

.line-number {
  display: block;
  color: #888;
}

pre {
  flex: 1;
  padding: 16px;
  overflow-x: auto;
  margin: 0;
  background: #1e1e1e;
  min-width: 0;
}

pre.expanded {
  max-height: none;
  overflow: auto;
}

pre.collapsed {
  max-height: 300px;
  overflow-y: auto;
}

code.hljs {
  display: block;
  font-family: 'Fira Code', 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.6;
  white-space: pre;
}
</style>
