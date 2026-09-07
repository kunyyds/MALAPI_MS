/**
 * Vue Router 配置
 */

import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import DefaultLayout from '@/layouts/DefaultLayout.vue'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: DefaultLayout,
    redirect: '/matrix',
    children: [
      {
        path: 'matrix',
        name: 'Matrix',
        component: () => import('@/views/MatrixView.vue'),
        meta: { title: '战术-技术矩阵' }
      },
      {
        path: 'statistics',
        name: 'Statistics',
        component: () => import('@/views/StatisticsView.vue'),
        meta: { title: '映射统计' }
      },
      {
        path: 'technique/:techId',
        name: 'TechniqueDetail',
        component: () => import('@/views/TechniqueDetailView.vue'),
        meta: { title: '技术详情' }
      },
      {
        path: 'component/:id',
        name: 'ComponentDetail',
        component: () => import('@/views/ComponentDetailView.vue'),
        meta: { title: '组件详情' }
      },
      {
        path: 'search',
        name: 'Search',
        component: () => import('@/views/SearchView.vue'),
        meta: { title: '搜索' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 路由守卫 - 设置页面标题
router.beforeEach((to) => {
  const title = to.meta.title as string || 'MalAPI_MS'
  document.title = `${title} - MalAPI_MS`
})

export default router
