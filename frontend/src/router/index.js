import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layout/index.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '工作台', icon: 'DataBoard' }
      },
      {
        path: 'spots',
        name: 'Spots',
        component: () => import('@/views/spots/index.vue'),
        meta: { title: '景点管理', icon: 'Location' }
      },
      {
        path: 'spots/:id/editor',
        name: 'SpotEditor',
        component: () => import('@/views/spots/Editor.vue'),
        meta: { title: '内容编辑', icon: 'Edit', hidden: true }
      },
      {
        path: 'media',
        name: 'MediaLibrary',
        component: () => import('@/views/media/index.vue'),
        meta: { title: '素材库', icon: 'PictureFilled' }
      },
      {
        path: 'translations',
        name: 'Translations',
        component: () => import('@/views/translations/index.vue'),
        meta: { title: '多语言翻译', icon: 'ChatDotRound' }
      },
      {
        path: 'publish',
        name: 'Publish',
        component: () => import('@/views/publish/index.vue'),
        meta: { title: '发布管理', icon: 'Promotion' }
      },
      {
        path: 'publish/preview/:id',
        name: 'MobilePreview',
        component: () => import('@/views/publish/MobilePreview.vue'),
        meta: { title: '手机端预览', icon: 'Iphone', hidden: true }
      },
      {
        path: 'audit',
        name: 'Audit',
        component: () => import('@/views/audit/index.vue'),
        meta: { title: '审计日志', icon: 'Document' }
      }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('user')
  const needsAuth = to.meta.requiresAuth !== false

  if (needsAuth) {
    try {
      const parsed = JSON.parse(token)
      if (parsed?.token) {
        next()
      } else {
        next({ path: '/login', query: { redirect: to.fullPath } })
      }
    } catch {
      next({ path: '/login', query: { redirect: to.fullPath } })
    }
  } else {
    next()
  }
})

export default router
