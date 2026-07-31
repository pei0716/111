import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/upload'
  },
  {
    path: '/upload',
    name: 'Upload',
    component: () => import('@/views/UploadView.vue'),
    meta: {
      title: '文件上传 - 麻醉科围术期智能辅助决策与培训系统'
    }
  },
  {
    path: '/result',
    name: 'Result',
    component: () => import('@/views/ResultView.vue'),
    meta: {
      title: '分析结果 - 麻醉科围术期智能辅助决策与培训系统'
    }
  },
  {
    path: '/plan',
    name: 'AnesthesiaPlan',
    component: () => import('@/views/AnesthesiaPlanView.vue'),
    meta: {
      title: '麻醉方案辅助推荐 - 麻醉科围术期智能辅助决策与培训系统'
    }
  },
  {
    path: '/plan-risk',
    name: 'PlanRiskAnalysis',
    component: () => import('@/views/PlanRiskAnalysisView.vue'),
    meta: {
      title: '麻醉方案风险审核 - 麻醉科围术期智能辅助决策与培训系统'
    }
  },
  {
    path: '/conversation',
    name: 'ConsentConversation',
    component: () => import('@/views/ConsentConversationView.vue'),
    meta: {
      title: '麻醉知情谈话辅助 - 麻醉科围术期智能辅助决策与培训系统'
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, _from, next) => {
  if (to.meta.title) {
    document.title = to.meta.title as string
  }
  next()
})

export default router
