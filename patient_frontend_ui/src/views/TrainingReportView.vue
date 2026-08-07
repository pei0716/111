<template>
  <div class="training-report">
    <header class="report-header"><div><el-button text @click="router.push('/training')"><el-icon><Back /></el-icon>病例库</el-button><h2>{{ report?.case_title || '训练报告' }}</h2></div><el-button type="primary" @click="router.push(`/training/case/${report?.case_id}`)"><el-icon><Refresh /></el-icon>再次训练</el-button></header>
    <el-skeleton v-if="loading" :rows="8" animated />
    <template v-else-if="report">
      <el-alert :title="report.disclaimer" type="warning" :closable="false" show-icon />
      <section class="score-band"><div class="score-number"><strong>{{ report.overall_score }}</strong><span>总分 / 100</span></div><div><el-tag :type="report.passed ? 'success' : 'warning'" size="large">{{ report.passed ? '达到练习目标' : report.grade }}</el-tag><p>{{ report.feedback.summary }}</p></div></section>
      <section class="report-section"><h3>能力维度</h3><div class="dimension-list"><div v-for="(item, name) in report.dimension_scores" :key="name" class="dimension-row"><span>{{ name }}</span><el-progress :percentage="item.percentage" :stroke-width="12" /><strong>{{ item.percentage }}</strong></div></div></section>
      <el-alert v-if="report.critical_errors.length" title="需要优先复盘的严重错误" type="error" :closable="false" show-icon><ul><li v-for="item in report.critical_errors" :key="item.question_id">{{ item.question }}</li></ul></el-alert>
      <section class="report-section"><h3>智能解析反馈</h3><div class="feedback-grid"><div><h4>做得较好的地方</h4><ul><li v-for="item in report.feedback.strengths" :key="item">{{ item }}</li></ul></div><div><h4>需要改进</h4><ul><li v-for="item in report.feedback.improvements" :key="item">{{ item }}</li></ul></div><div><h4>下一步练习</h4><ul><li v-for="item in report.feedback.next_steps" :key="item">{{ item }}</li></ul></div></div></section>
      <section class="report-section"><h3>决策复盘</h3><article v-for="item in report.decision_results" :key="item.question_id" class="decision-result" :class="{ critical: item.critical_error }"><div class="decision-title"><strong>{{ item.question }}</strong><el-tag :type="item.critical_error ? 'danger' : item.score === item.max_score ? 'success' : 'warning'" size="small">{{ item.score }} / {{ item.max_score }}</el-tag></div><p>你的选择：{{ item.selected_option_text }}</p><div class="decision-feedback">{{ item.feedback }}</div></article></section>
    </template>
    <el-empty v-else description="训练报告不存在"><el-button type="primary" @click="router.push('/training')">返回病例库</el-button></el-empty>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Back, Refresh } from '@element-plus/icons-vue'
import { TrainingService } from '@/services/training'
import type { TrainingReport } from '@/types'
const route = useRoute(); const router = useRouter(); const report = ref<TrainingReport>(); const loading = ref(true)
onMounted(async () => { try { report.value = (await TrainingService.getReport(String(route.params.attempt_id))).report } catch (error) { ElMessage.error(error instanceof Error ? error.message : '报告加载失败') } finally { loading.value = false } })
</script>

<style scoped>
.training-report{max-width:1080px;margin:0 auto}.report-header{display:flex;align-items:flex-end;justify-content:space-between;margin-bottom:18px}.report-header h2{margin:8px 0 0;font-size:24px}.score-band{display:flex;align-items:center;gap:28px;padding:22px;margin:20px 0;border:1px solid #b3e19d;border-radius:6px;background:#f0f9eb}.score-number{display:flex;flex-direction:column;align-items:center;min-width:130px;border-right:1px solid #c2e7b0;padding-right:28px}.score-number strong{color:#67c23a;font-size:52px;line-height:1}.score-number span{margin-top:6px;color:#606266;font-size:13px}.score-band p{margin:12px 0 0;color:#606266;line-height:1.7}.report-section{padding:24px 0;border-bottom:1px solid #dcdfe6}.report-section h3{margin:0 0 16px;font-size:18px}.dimension-list{display:grid;gap:14px}.dimension-row{display:grid;grid-template-columns:130px 1fr 40px;align-items:center;gap:14px}.dimension-row strong{text-align:right}.feedback-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.feedback-grid>div{padding:16px;border:1px solid #dcdfe6;border-radius:6px}.feedback-grid h4{margin:0 0 10px}.feedback-grid ul,.report-section>ul{margin:0 0 0 18px;color:#606266;line-height:1.7}.decision-result{padding:15px 16px;margin-bottom:10px;border:1px solid #dcdfe6;border-radius:6px}.decision-result.critical{border-left:4px solid #f56c6c;background:#fef0f0}.decision-title{display:flex;align-items:center;justify-content:space-between;gap:12px}.decision-title strong{line-height:1.5}.decision-result p{margin:9px 0;color:#606266}.decision-feedback{padding:10px 12px;background:#f5f7fa;color:#606266;line-height:1.6}@media(max-width:700px){.report-header{align-items:flex-start;flex-direction:column;gap:12px}.score-band{align-items:flex-start;flex-direction:column}.score-number{border-right:0;border-bottom:1px solid #c2e7b0;padding:0 0 15px;width:100%}.feedback-grid{grid-template-columns:1fr}.dimension-row{grid-template-columns:95px 1fr 35px}}
</style>
