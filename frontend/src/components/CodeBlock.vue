<script setup lang="ts">
/**
 * 代码块组件 - 带语法高亮和复制功能
 */

import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import hljs from 'highlight.js'
import 'highlight.js/styles/atom-one-dark.css'

const props = defineProps<{
  code: string
  language?: string
}>()

const codeRef = ref<HTMLElement | null>(null)

onMounted(() => {
  if (codeRef.value) {
    hljs.highlightElement(codeRef.value)
  }
})

async function copyCode() {
  try {
    await navigator.clipboard.writeText(props.code)
    ElMessage.success('代码已复制到剪贴板')
  } catch {
    ElMessage.error('复制失败')
  }
}
</script>

<template>
  <div class="code-block">
    <div class="code-header">
      <span class="language-tag">{{ language || 'cpp' }}</span>
      <el-button size="small" @click="copyCode">复制</el-button>
    </div>
    <pre><code ref="codeRef" class="hljs">{{ code }}</code></pre>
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

pre {
  padding: 16px;
  overflow-x: auto;
  margin: 0;
  background: #1e1e1e;
}

code.hljs {
  font-family: 'Fira Code', 'Consolas', 'Monaco', monospace;
  font-size: 14px;
  line-height: 1.6;
}
</style>
