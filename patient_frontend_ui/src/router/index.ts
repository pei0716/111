import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const doctorMeta = (title: string) => ({ title, role: 'doctor' })

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'RoleLanding',
    component: () => import('@/views/RoleLandingView.vue'),
    meta: { title: '系统入口 - 麻醉科围术期智能辅助决策与培训系统', public: true }
  },
  { path: '/doctor', redirect: '/doctor/upload', meta: doctorMeta('医生端') },
  {
    path: '/doctor/upload', name: 'DoctorUpload',
    component: () => import('@/views/UploadView.vue'),
    meta: doctorMeta('医生端文件上传 - 麻醉科围术期智能辅助决策与培训系统')
  },
  {
    path: '/doctor/result', name: 'DoctorResult',
    component: () => import('@/views/ResultView.vue'),
    meta: doctorMeta('医生端风险画像 - 麻醉科围术期智能辅助决策与培训系统')
  },
  {
    path: '/doctor/plan', name: 'DoctorPlan',
    component: () => import('@/views/AnesthesiaPlanView.vue'),
    meta: doctorMeta('医生端麻醉方案 - 麻醉科围术期智能辅助决策与培训系统')
  },
  {
    path: '/doctor/plan-risk', name: 'DoctorPlanRisk',
    component: () => import('@/views/PlanRiskAnalysisView.vue'),
    meta: doctorMeta('医生端方案风险审核 - 麻醉科围术期智能辅助决策与培训系统')
  },
  {
    path: '/doctor/conversation', name: 'DoctorConversation',
    component: () => import('@/views/ConsentConversationView.vue'),
    meta: doctorMeta('医生端知情谈话 - 麻醉科围术期智能辅助决策与培训系统')
  },
  { path: '/upload', redirect: '/doctor/upload' },
  { path: '/result', redirect: '/doctor/result' },
  { path: '/plan', redirect: '/doctor/plan' },
  { path: '/plan-risk', redirect: '/doctor/plan-risk' },
  { path: '/conversation', redirect: '/doctor/conversation' },
  {
    path: '/training', name: 'TrainingHome',
    component: () => import('@/views/TrainingHomeView.vue'),
    meta: { title: '培训端病例库 - 麻醉科围术期智能辅助决策与培训系统', role: 'training' }
  },
  {
    path: '/training/case/:case_id', name: 'TrainingCase',
    component: () => import('@/views/TrainingCaseView.vue'),
    meta: { title: '培训端模拟决策 - 麻醉科围术期智能辅助决策与培训系统', role: 'training' }
  },
  {
    path: '/training/report/:attempt_id', name: 'TrainingReport',
    component: () => import('@/views/TrainingReportView.vue'),
    meta: { title: '培训端评分报告 - 麻醉科围术期智能辅助决策与培训系统', role: 'training' }
  },
  {
    path: '/management', name: 'ManagementHome',
    component: () => import('@/views/ManagementHomeView.vue'),
    meta: { title: '管理端 - 麻醉科围术期智能辅助决策与培训系统', role: 'management' }
  },
  {
    path: '/management/knowledge', name: 'ManagementKnowledge',
    component: () => import('@/views/ManagementKnowledgeView.vue'),
    meta: { title: '知识库维护 - 麻醉科围术期智能辅助决策与培训系统', role: 'management' }
  }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, _from, next) => {
  if (to.meta.title) document.title = to.meta.title as string
  next()
})

export default router
