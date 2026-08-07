<template>
  <div class="management-view">
    <div class="view-header">
      <div>
        <div class="title-row"><h2>管理端概览</h2><el-tag type="warning">演示占位</el-tag></div>
        <p>病例、评分规则、培训记录和系统配置将在此处统一管理。</p>
      </div>
      <el-button @click="router.push('/')"><el-icon><SwitchButton /></el-icon>切换工作空间</el-button>
    </div>
    <el-alert title="管理端尚未接入真实数据管理功能" description="当前版本先展示角色分层入口，病例和评分规则仍由项目内置数据提供。" type="info" :closable="false" show-icon />
    <div class="management-grid">
      <div v-for="item in cards" :key="item.title" class="management-card">
        <el-icon><component :is="item.icon" /></el-icon><h3>{{ item.title }}</h3><p>{{ item.description }}</p><el-tag size="small" type="info">后续建设</el-tag>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { DataAnalysis, Document, Setting, SwitchButton } from '@element-plus/icons-vue'
const router = useRouter()
const cards = [
  { title: '病例内容管理', description: '创建、审核和发布培训病例。', icon: Document },
  { title: '评分规则管理', description: '维护决策点、权重和严重错误规则。', icon: Setting },
  { title: '培训数据分析', description: '查看训练完成率、得分和薄弱能力。', icon: DataAnalysis }
]
</script>

<style scoped>
.management-view { max-width: 1120px; margin: 0 auto; }
.view-header,.title-row { display:flex; align-items:center; }
.view-header { justify-content:space-between; gap:18px; margin-bottom:18px; }
.title-row { gap:10px; flex-wrap:wrap; }
h2 { margin:0; font-size:24px; } .view-header p { margin:8px 0 0; color:#606266; }
.management-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; margin-top:24px; }
.management-card { padding:22px; border:1px solid #dcdfe6; border-radius:6px; background:#fff; }
.management-card > .el-icon { color:#e6a23c; font-size:25px; } .management-card h3 { margin:16px 0 8px; }
.management-card p { min-height:44px; color:#606266; line-height:1.6; }
@media(max-width:700px){.view-header{align-items:flex-start;flex-direction:column}.management-grid{grid-template-columns:1fr}}
</style>
