<script setup lang="ts">
/**
 * 默认布局组件
 */

import { useRouter } from 'vue-router'

const router = useRouter()

function goToMatrix() {
  router.push({ name: 'Matrix' })
}

function goToSearch() {
  router.push({ name: 'Search' })
}

function goToStatistics() {
  router.push({ name: 'Statistics' })
}
</script>

<template>
  <div class="default-layout">
    <header class="app-header">
      <div class="header-content">
        <div class="logo">
          <h1 @click="goToMatrix" class="logo-text">MalAPI_MS</h1>
          <span class="logo-subtitle">恶意软件 API 组件管理系统</span>
        </div>
        <nav class="header-nav">
          <a @click="goToMatrix" :class="{ active: $route.name === 'Matrix' }">矩阵视图</a>
          <a @click="goToStatistics" :class="{ active: $route.name === 'Statistics' }">映射统计</a>
          <a @click="goToSearch" :class="{ active: $route.name === 'Search' }">搜索</a>
        </nav>
      </div>
    </header>
    <main class="app-main">
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.default-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 64px;
}

.logo {
  display: flex;
  flex-direction: column;
  cursor: pointer;
}

.logo-text {
  font-size: 24px;
  font-weight: 600;
  color: #409eff;
  margin: 0;
}

.logo-subtitle {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.header-nav {
  display: flex;
  gap: 24px;
}

.header-nav a {
  cursor: pointer;
  padding: 8px 16px;
  border-radius: 4px;
  transition: all 0.3s;
  color: #606266;
}

.header-nav a:hover {
  background: #f5f7fa;
  color: #409eff;
}

.header-nav a.active {
  background: #409eff;
  color: #fff;
}

.app-main {
  flex: 1;
  background: #f5f7fa;
  padding: 24px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    height: auto;
    padding: 12px 16px;
    gap: 12px;
  }

  .header-nav {
    width: 100%;
    justify-content: center;
  }

  .app-main {
    padding: 16px;
  }
}
</style>
