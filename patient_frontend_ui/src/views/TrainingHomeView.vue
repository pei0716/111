<template>
  <div class="training-home">
    <header class="page-header">
      <div><div class="title-row"><h2>麻醉岗位培训</h2><el-tag type="success" effect="dark">培训端</el-tag></div><p>选择病例，完成关键麻醉决策并获得即时评分与解析。</p></div>
      <el-button @click="router.push('/')"><el-icon><SwitchButton /></el-icon>切换工作空间</el-button>
    </header>
    <el-alert title="培训结果用于练习与复盘，不代表临床能力认证" type="warning" :closable="false" show-icon />
    <div v-loading="loading" class="case-grid">
      <article v-for="item in cases" :key="item.id" class="case-card">
        <div class="case-card-header"><el-tag size="small" type="info">{{ item.category }}</el-tag><span>{{ item.estimated_minutes }} 分钟</span></div>
        <h3>{{ item.title }}</h3><p class="profile">{{ item.patient_profile }}</p>
        <div class="focus-list"><el-tag v-for="focus in item.focus" :key="focus" size="small">{{ focus }}</el-tag></div>
        <div class="case-footer"><el-tag :type="difficulty_type[item.difficulty]" size="small">{{ item.difficulty }}</el-tag><el-button type="primary" @click="router.push(`/training/case/${item.id}`)">开始训练<el-icon><ArrowRight /></el-icon></el-button></div>
      </article>
    </div>
    <el-empty v-if="!loading && !cases.length" description="暂时无法加载病例库" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { ArrowRight, SwitchButton } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { TrainingService } from '@/services/training'
import type { TrainingCaseSummary } from '@/types'
const router = useRouter(); const cases = ref<TrainingCaseSummary[]>([]); const loading = ref(false)
const difficulty_type: Record<string, 'success'|'warning'|'danger'> = { 初级:'success', 中级:'warning', 高级:'danger' }
onMounted(async () => { try { loading.value = true; cases.value = (await TrainingService.listCases()).cases } catch (error) { ElMessage.error(error instanceof Error ? error.message : '病例加载失败') } finally { loading.value = false } })
</script>

<style scoped>
.training-home{max-width:1200px;margin:0 auto}.page-header,.title-row,.case-card-header,.case-footer{display:flex;align-items:center}.page-header{justify-content:space-between;gap:18px;margin-bottom:18px}.title-row{gap:10px;flex-wrap:wrap}h2{margin:0;font-size:24px}.page-header p{margin:8px 0 0;color:#606266}.case-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:24px}.case-card{display:flex;flex-direction:column;min-height:270px;padding:20px;border:1px solid #dcdfe6;border-radius:6px;background:white}.case-card-header{justify-content:space-between;color:#909399;font-size:13px}.case-card h3{margin:18px 0 8px;font-size:19px}.profile{flex:1;margin:0;color:#606266;line-height:1.7}.focus-list{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0}.case-footer{justify-content:space-between;gap:12px}.case-footer .el-button .el-icon{margin-left:4px}@media(max-width:700px){.page-header{align-items:flex-start;flex-direction:column}.case-grid{grid-template-columns:1fr}}
</style>
