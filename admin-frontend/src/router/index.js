/**
 * 路由配置
 */

import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/LoginView.vue'),
    meta: { title: '登录', hideMenu: true }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/DashboardView.vue'),
        meta: { title: '数据大屏', icon: 'DataBoard' }
      },
      {
        path: 'knowledge',
        name: 'Knowledge',
        redirect: '/knowledge/documents',
        meta: { title: '知识库管理', icon: 'Collection' },
        children: [
          {
            path: 'documents',
            name: 'Documents',
            component: () => import('@/views/knowledge/DocumentsView.vue'),
            meta: { title: '文档管理' }
          },
          {
            path: 'qa-pairs',
            name: 'QAPairs',
            component: () => import('@/views/knowledge/QAPairsView.vue'),
            meta: { title: '问答对管理' }
          },
          {
            path: 'graph',
            name: 'KnowledgeGraph',
            component: () => import('@/views/knowledge/GraphView.vue'),
            meta: { title: '知识图谱' }
          }
        ]
      },
      {
        path: 'attractions',
        name: 'Attractions',
        component: () => import('@/views/attractions/AttractionsView.vue'),
        meta: { title: '景点管理', icon: 'Location' }
      },
      {
        path: 'stories',
        name: 'Stories',
        component: () => import('@/views/stories/StoriesView.vue'),
        meta: { title: '故事管理', icon: 'Reading' }
      },
      {
        path: 'digital-human',
        name: 'DigitalHuman',
        component: () => import('@/views/digital-human/DigitalHumanView.vue'),
        meta: { title: '数字人配置', icon: 'User' }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('@/views/users/UsersView.vue'),
        meta: { title: '用户管理', icon: 'UserFilled' }
      },
      {
        path: 'analytics',
        name: 'Analytics',
        component: () => import('@/views/analytics/AnalyticsView.vue'),
        meta: { title: '数据分析', icon: 'TrendCharts' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title || '管理后台'} - 灵山胜境AI导游`

  // 检查登录状态
  const token = localStorage.getItem('admin_token')
  if (to.path !== '/login' && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
