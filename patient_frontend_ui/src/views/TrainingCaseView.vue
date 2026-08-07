<template>
  <div class="training-case">
    <header class="case-header">
      <div><el-button text @click="router.push('/training')"><el-icon><Back /></el-icon>病例库</el-button><h2>{{ case_data?.title || '加载病例中...' }}</h2></div>
      <div class="timer"><el-icon><Timer /></el-icon>{{ formatSeconds(elapsed_seconds) }}</div>
    </header>
    <el-skeleton v-if="loading" :rows="8" animated />
    <template v-else-if="case_data">
      <section class="patient-band"><div><span>患者资料</span><p>{{ case_data.patient_profile }}</p></div><div><span>初始评估</span><p>{{ case_data.initial_assessment }}</p></div></section>
      <div class="progress-line"><div><strong>决策 {{ question_index + 1 }} / {{ case_data.questions.length }}</strong><span>{{ current_question.dimension }}</span></div><el-progress :percentage="progress" :show-text="false" /></div>
      <section class="decision-panel">
        <div class="question-label">当前关键决策</div><h3>{{ current_question.prompt }}</h3>
        <el-radio-group v-model="answers[current_question.id]" class="option-list">
          <el-radio v-for="option in current_question.options" :key="option.id" :value="option.id" border class="option-item"><span class="option-key">{{ option.id }}</span>{{ option.text }}</el-radio>
        </el-radio-group>
      </section>
      <div class="case-actions"><el-button :disabled="question_index === 0" @click="question_index--"><el-icon><ArrowLeft /></el-icon>上一题</el-button><el-button v-if="question_index < case_data.questions.length - 1" type="primary" :disabled="!answers[current_question.id]" @click="question_index++">下一题<el-icon><ArrowRight /></el-icon></el-button><el-button v-else type="success" :loading="submitting" :disabled="!answers[current_question.id]" @click="submitAttempt"><el-icon><CircleCheck /></el-icon>提交并查看评分</el-button></div>
    </template>
    <el-empty v-else description="病例加载失败"><el-button type="primary" @click="router.push('/training')">返回病例库</el-button></el-empty>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, ArrowRight, Back, CircleCheck, Timer } from '@element-plus/icons-vue'
import { TrainingService } from '@/services/training'
import type { TrainingCase } from '@/types'
const route = useRoute(); const router = useRouter(); const case_data = ref<TrainingCase>(); const loading = ref(true); const submitting = ref(false); const question_index = ref(0); const answers = ref<Record<string,string>>({}); const elapsed_seconds = ref(0); let timer: ReturnType<typeof setInterval> | undefined
const current_question = computed(() => case_data.value?.questions[question_index.value] || { id:'', prompt:'', dimension:'', options:[] })
const progress = computed(() => case_data.value ? Math.round((question_index.value + 1) / case_data.value.questions.length * 100) : 0)
const formatSeconds = (seconds:number) => `${String(Math.floor(seconds / 60)).padStart(2,'0')}:${String(seconds % 60).padStart(2,'0')}`
onMounted(async () => { try { case_data.value = (await TrainingService.getCase(String(route.params.case_id))).case; timer = setInterval(() => elapsed_seconds.value++,1000) } catch (error) { ElMessage.error(error instanceof Error ? error.message : '病例加载失败') } finally { loading.value = false } })
onBeforeUnmount(() => { if (timer) clearInterval(timer) })
const submitAttempt = async () => { if (!case_data.value) return; if (Object.keys(answers.value).length !== case_data.value.questions.length) { ElMessage.warning('请完成所有决策点后再提交'); return }; try { submitting.value = true; const response = await TrainingService.evaluate(case_data.value.id, answers.value, elapsed_seconds.value); router.push(`/training/report/${response.report.attempt_id}`) } catch (error) { ElMessage.error(error instanceof Error ? error.message : '评分提交失败') } finally { submitting.value = false } }
</script>

<style scoped>
.training-case{max-width:1080px;margin:0 auto}.case-header,.case-header>div:first-child,.timer,.progress-line>div,.case-actions{display:flex;align-items:center}.case-header{justify-content:space-between;margin-bottom:16px}.case-header h2{margin:8px 0 0;font-size:24px}.timer{gap:7px;color:#606266;font-family:ui-monospace,SFMono-Regular,Consolas,monospace}.patient-band{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1px;margin-bottom:22px;background:#dcdfe6;border:1px solid #dcdfe6}.patient-band>div{padding:17px;background:#fff}.patient-band span,.question-label{color:#909399;font-size:13px}.patient-band p{margin:8px 0 0;line-height:1.7}.progress-line{margin-bottom:18px}.progress-line>div{justify-content:space-between;margin-bottom:8px}.progress-line span{color:#606266}.decision-panel{padding:28px;border:1px solid #dcdfe6;border-radius:6px;background:#fff}.decision-panel h3{margin:10px 0 24px;font-size:20px;line-height:1.5}.option-list{display:flex;flex-direction:column;gap:12px}.option-item{width:100%;height:auto!important;min-height:50px;margin:0!important;padding:14px 16px!important;white-space:normal;line-height:1.6}.option-key{display:inline-grid;place-items:center;width:24px;height:24px;margin-right:10px;border-radius:50%;background:#ecf5ff;color:#409eff;font-weight:600}.case-actions{justify-content:space-between;margin-top:18px}.case-actions .el-button+.el-button{margin-left:8px}@media(max-width:700px){.patient-band{grid-template-columns:1fr}.case-header{align-items:flex-start;flex-direction:column;gap:12px}.decision-panel{padding:18px}}
</style>
