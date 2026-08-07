<template>
  <div class="risk-review-view">
    <el-empty v-if="!analysis" description="暂无麻醉方案风险审核结果">
      <input
        ref="risk_json_input"
        class="json-file-input"
        type="file"
        accept=".json,application/json"
        @change="handleRiskJsonSelected"
      />
      <el-button type="primary" :loading="is_importing" @click="risk_json_input?.click()">
        <el-icon><Upload /></el-icon>
        上传审核结果
      </el-button>
    </el-empty>

    <template v-else>
      <header class="page-header">
        <div>
          <div class="title-row">
            <h2>麻醉方案风险审核</h2>
            <el-tag type="warning" effect="dark">风险审核辅助</el-tag>
          </div>
          <p>按麻醉方式、患者因素与手术风险筛选靶向关键指标</p>
        </div>
        <el-button @click="router.push('/doctor/plan')">
          <el-icon><Back /></el-icon>
          麻醉方案
        </el-button>
      </header>

      <el-alert
        class="positioning-alert"
        title="审核结论必须由麻醉医生逐项确认"
        type="warning"
        :closable="false"
        show-icon
      >
        {{ analysis.disclaimer }}
      </el-alert>

      <section class="statistics-band" aria-label="审核统计">
        <div>
          <strong>{{ analysis.statistics.total }}</strong>
          <span>关键指标</span>
        </div>
        <div class="stat-danger">
          <strong>{{ analysis.statistics.high_priority }}</strong>
          <span>高优先级</span>
        </div>
        <div class="stat-warning">
          <strong>{{ analysis.statistics.pending }}</strong>
          <span>待确认</span>
        </div>
        <div class="stat-success">
          <strong>{{ analysis.statistics.confirmed }}</strong>
          <span>已确认</span>
        </div>
        <div>
          <strong>{{ analysis.statistics.adjustment_required }}</strong>
          <span>需调整</span>
        </div>
      </section>

      <section class="summary-section">
        <h3>风险审核摘要</h3>
        <p>{{ analysis.summary }}</p>
      </section>

      <section class="basis-section">
        <h3>靶向筛选依据</h3>
        <div class="basis-grid">
          <div v-for="basis in basis_groups" :key="basis.label" class="basis-column">
            <div class="basis-heading">
              <el-icon><component :is="basis.icon" /></el-icon>
              <span>{{ basis.label }}</span>
            </div>
            <div class="basis-tags">
              <el-tag v-for="item in basis.items" :key="item" type="info">{{ item }}</el-tag>
              <span v-if="!basis.items.length" class="empty-copy">待补充</span>
            </div>
          </div>
        </div>
      </section>

      <section class="indicator-section">
        <div class="section-toolbar">
          <div>
            <h3>异常指标闭环</h3>
            <span>显示 {{ filtered_indicators.length }} / {{ analysis.indicators.length }} 项</span>
          </div>
          <div class="filters">
            <el-select v-model="priority_filter" aria-label="优先级筛选" style="width: 130px">
              <el-option label="全部优先级" value="all" />
              <el-option label="高优先级" value="高" />
              <el-option label="中优先级" value="中" />
              <el-option label="低优先级" value="低" />
            </el-select>
            <el-select v-model="status_filter" aria-label="确认状态筛选" style="width: 140px">
              <el-option label="全部状态" value="all" />
              <el-option label="待确认" value="pending" />
              <el-option label="已确认" value="confirmed" />
              <el-option label="需调整" value="adjustment_required" />
              <el-option label="不适用" value="not_applicable" />
            </el-select>
          </div>
        </div>

        <el-empty v-if="!filtered_indicators.length" description="没有符合筛选条件的指标" />

        <article
          v-for="item in filtered_indicators"
          :key="item.id"
          class="indicator-record"
          :class="`priority-${item.priority}`"
        >
          <div class="record-header">
            <div class="record-title">
              <span class="indicator-id">{{ item.id }}</span>
              <h4>{{ item.indicator }}</h4>
              <el-tag :type="priority_type[item.priority]" size="small">
                {{ item.priority }}优先级
              </el-tag>
              <el-tag :type="abnormality_type[item.abnormality]" size="small" effect="plain">
                {{ item.abnormality }}
              </el-tag>
            </div>
            <el-tag :type="confirmation_type[item.doctor_confirmation.status]" effect="dark">
              {{ confirmation_text[item.doctor_confirmation.status] }}
            </el-tag>
          </div>

          <div class="closed-loop-grid">
            <div>
              <span class="field-label">异常指标 / 当前值</span>
              <p>{{ item.observed_value }}</p>
            </div>
            <div>
              <span class="field-label">麻醉风险</span>
              <p>{{ item.anesthesia_risk }}</p>
            </div>
            <div>
              <span class="field-label">处理建议</span>
              <p>{{ item.recommendation }}</p>
            </div>
          </div>

          <div class="confirmation-question">
            <el-icon><QuestionFilled /></el-icon>
            <div>
              <span>医生确认问题</span>
              <p>{{ item.confirmation_question }}</p>
            </div>
          </div>

          <div class="record-footer">
            <div class="source-refs">
              <span>依据</span>
              <el-tag v-for="source in item.source_refs" :key="source" size="small" type="info">
                {{ source }}
              </el-tag>
            </div>
            <el-button type="primary" plain :icon="EditPen" @click="openConfirmation(item)">
              {{ item.doctor_confirmation.status === 'pending' ? '医生确认' : '修改确认' }}
            </el-button>
          </div>

          <div v-if="item.doctor_confirmation.status !== 'pending'" class="confirmed-detail">
            <el-icon><CircleCheck /></el-icon>
            <span>
              {{ item.doctor_confirmation.reviewer_name }} ·
              {{ formatTime(item.doctor_confirmation.confirmed_at) }}
            </span>
            <span v-if="item.doctor_confirmation.comments" class="confirmation-comments">
              {{ item.doctor_confirmation.comments }}
            </span>
          </div>
        </article>
      </section>
    </template>

    <el-dialog v-model="confirmation_dialog_visible" title="关键指标医生确认" width="560px">
      <div v-if="selected_indicator" class="dialog-indicator">
        <span>{{ selected_indicator.id }}</span>
        <strong>{{ selected_indicator.indicator }}</strong>
        <p>{{ selected_indicator.confirmation_question }}</p>
      </div>
      <el-form label-position="top">
        <el-form-item label="确认结论">
          <el-radio-group v-model="confirmation_form.decision">
            <el-radio-button value="confirmed">确认风险及建议</el-radio-button>
            <el-radio-button value="adjustment_required">需要调整</el-radio-button>
            <el-radio-button value="not_applicable">不适用</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="确认医生">
          <el-input v-model="confirmation_form.reviewer_name" maxlength="40" />
        </el-form-item>
        <el-form-item label="工号（选填）">
          <el-input v-model="confirmation_form.reviewer_id" maxlength="40" />
        </el-form-item>
        <el-form-item
          :label="confirmation_form.decision === 'adjustment_required' ? '调整意见' : '确认意见（选填）'"
        >
          <el-input
            v-model="confirmation_form.comments"
            type="textarea"
            :rows="4"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="confirmation_dialog_visible = false">取消</el-button>
        <el-button type="primary" :loading="confirmation_submitting" @click="submitConfirmation">
          提交确认
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Back,
  CircleCheck,
  EditPen,
  FirstAidKit,
  Operation,
  QuestionFilled,
  TrendCharts,
  Upload
} from '@element-plus/icons-vue'
import { AnalysisService } from '@/services/analysis'
import { useAnalysisStore } from '@/stores/analysis'
import type {
  IndicatorAbnormality,
  IndicatorConfirmationDecision,
  IndicatorConfirmationStatus,
  IndicatorPriority,
  PlanRiskAnalysis,
  PlanRiskIndicator
} from '@/types'
import { isPlanRiskAnalysis, readLocalJson } from '@/utils/resultJson'

const router = useRouter()
const analysis_store = useAnalysisStore()
const analysis = computed(() => analysis_store.plan_risk_analysis)
const risk_json_input = ref<HTMLInputElement>()
const is_importing = ref(false)
const priority_filter = ref<'all' | IndicatorPriority>('all')
const status_filter = ref<'all' | IndicatorConfirmationStatus>('all')

const priority_type: Record<IndicatorPriority, 'danger' | 'warning' | 'info'> = {
  高: 'danger',
  中: 'warning',
  低: 'info'
}
const abnormality_type: Record<IndicatorAbnormality, 'danger' | 'warning' | 'info'> = {
  异常: 'danger',
  需关注: 'warning',
  信息缺失: 'info',
  方案冲突: 'danger'
}
const confirmation_type: Record<IndicatorConfirmationStatus, 'warning' | 'success' | 'danger' | 'info'> = {
  pending: 'warning',
  confirmed: 'success',
  adjustment_required: 'danger',
  not_applicable: 'info'
}
const confirmation_text: Record<IndicatorConfirmationStatus, string> = {
  pending: '待确认',
  confirmed: '已确认',
  adjustment_required: '需调整',
  not_applicable: '不适用'
}

const basis_groups = computed(() => [
  { label: '麻醉方式', icon: Operation, items: analysis.value?.screening_basis.anesthesia_methods || [] },
  { label: '患者因素', icon: FirstAidKit, items: analysis.value?.screening_basis.patient_factors || [] },
  { label: '手术风险', icon: TrendCharts, items: analysis.value?.screening_basis.surgery_factors || [] }
])

const filtered_indicators = computed(() => (analysis.value?.indicators || []).filter((item) => (
  (priority_filter.value === 'all' || item.priority === priority_filter.value) &&
  (status_filter.value === 'all' || item.doctor_confirmation.status === status_filter.value)
)))

const handleRiskJsonSelected = async (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return

  try {
    is_importing.value = true
    const payload = await readLocalJson(file)
    if (!isPlanRiskAnalysis(payload)) {
      throw new Error('文件不是有效的 anesthesia_plan_risk_analysis.json')
    }
    analysis_store.setTaskId('')
    analysis_store.setPlanRiskAnalysis(payload)
    ElMessage.success('麻醉方案风险审核结果已载入')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '审核结果载入失败')
  } finally {
    is_importing.value = false
  }
}

const confirmation_dialog_visible = ref(false)
const confirmation_submitting = ref(false)
const selected_indicator = ref<PlanRiskIndicator>()
const confirmation_form = reactive({
  decision: 'confirmed' as IndicatorConfirmationDecision,
  reviewer_name: '',
  reviewer_id: '',
  comments: ''
})

const openConfirmation = (item: PlanRiskIndicator) => {
  selected_indicator.value = item
  confirmation_form.decision = item.doctor_confirmation.decision || 'confirmed'
  confirmation_form.reviewer_name = item.doctor_confirmation.reviewer_name || ''
  confirmation_form.reviewer_id = item.doctor_confirmation.reviewer_id || ''
  confirmation_form.comments = item.doctor_confirmation.comments || ''
  confirmation_dialog_visible.value = true
}

const withLocalConfirmation = (
  current: PlanRiskAnalysis,
  indicator_id: string
): PlanRiskAnalysis => {
  const indicators = current.indicators.map((item) => item.id === indicator_id ? {
    ...item,
    doctor_confirmation: {
      status: confirmation_form.decision,
      decision: confirmation_form.decision,
      reviewer_name: confirmation_form.reviewer_name.trim(),
      reviewer_id: confirmation_form.reviewer_id.trim() || null,
      comments: confirmation_form.comments.trim() || null,
      confirmed_at: new Date().toISOString()
    }
  } : item)
  const statuses = indicators.map((item) => item.doctor_confirmation.status)
  return {
    ...current,
    indicators,
    statistics: {
      ...current.statistics,
      pending: statuses.filter((status) => status === 'pending').length,
      confirmed: statuses.filter((status) => status === 'confirmed').length,
      adjustment_required: statuses.filter((status) => status === 'adjustment_required').length,
      not_applicable: statuses.filter((status) => status === 'not_applicable').length
    }
  }
}

const submitConfirmation = async () => {
  if (!analysis.value || !selected_indicator.value) return
  if (!confirmation_form.reviewer_name.trim()) {
    ElMessage.warning('请填写确认医生姓名')
    return
  }
  if (confirmation_form.decision === 'adjustment_required' && !confirmation_form.comments.trim()) {
    ElMessage.warning('选择需要调整时必须填写调整意见')
    return
  }

  if (!analysis_store.task_id) {
    analysis_store.setPlanRiskAnalysis(
      withLocalConfirmation(analysis.value, selected_indicator.value.id)
    )
    confirmation_dialog_visible.value = false
    ElMessage.success('本地医生确认状态已更新')
    return
  }

  try {
    confirmation_submitting.value = true
    const response = await AnalysisService.confirmPlanRiskIndicator(
      analysis_store.task_id,
      selected_indicator.value.id,
      {
        reviewer_name: confirmation_form.reviewer_name.trim(),
        reviewer_id: confirmation_form.reviewer_id.trim() || undefined,
        decision: confirmation_form.decision,
        comments: confirmation_form.comments.trim() || undefined
      }
    )
    analysis_store.setPlanRiskAnalysis(response.plan_risk_analysis)
    confirmation_dialog_visible.value = false
    ElMessage.success('医生确认已提交')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '医生确认提交失败')
  } finally {
    confirmation_submitting.value = false
  }
}

const formatTime = (value?: string | null) => value
  ? new Date(value).toLocaleString('zh-CN', { hour12: false })
  : ''
</script>

<style scoped>
.risk-review-view {
  max-width: 1280px;
  margin: 0 auto;
}

.json-file-input {
  display: none;
}

.page-header,
.title-row,
.section-toolbar,
.filters,
.record-header,
.record-title,
.record-footer,
.source-refs,
.basis-heading,
.confirmed-detail {
  display: flex;
  align-items: center;
}

.page-header {
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 18px;
}

.title-row {
  gap: 10px;
  flex-wrap: wrap;
}

.title-row h2 {
  margin: 0;
  font-size: 24px;
}

.page-header p {
  margin: 8px 0 0;
  color: #606266;
}

.positioning-alert {
  margin-bottom: 20px;
}

.statistics-band {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  border-block: 1px solid #dcdfe6;
  margin-bottom: 24px;
}

.statistics-band > div {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px 8px;
  border-right: 1px solid #ebeef5;
}

.statistics-band > div:last-child {
  border-right: 0;
}

.statistics-band strong {
  font-size: 24px;
  line-height: 1;
}

.statistics-band span {
  margin-top: 7px;
  color: #606266;
  font-size: 13px;
}

.stat-danger strong { color: #f56c6c; }
.stat-warning strong { color: #e6a23c; }
.stat-success strong { color: #67c23a; }

.summary-section,
.basis-section,
.indicator-section {
  padding: 0 0 24px;
  margin-bottom: 24px;
  border-bottom: 1px solid #dcdfe6;
}

.summary-section h3,
.basis-section h3,
.indicator-section h3 {
  margin: 0;
  font-size: 18px;
}

.summary-section p {
  margin: 10px 0 0;
  color: #303133;
  line-height: 1.8;
}

.basis-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 24px;
  margin-top: 16px;
}

.basis-column + .basis-column {
  border-left: 1px solid #ebeef5;
  padding-left: 24px;
}

.basis-heading {
  gap: 8px;
  font-weight: 600;
}

.basis-heading .el-icon {
  color: #409eff;
}

.basis-tags,
.source-refs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.basis-tags {
  margin-top: 10px;
}

.empty-copy {
  color: #909399;
}

.section-toolbar {
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
}

.section-toolbar > div:first-child > span {
  display: block;
  margin-top: 4px;
  color: #909399;
  font-size: 13px;
}

.filters {
  gap: 10px;
}

.indicator-record {
  padding: 18px 18px 18px 20px;
  margin-bottom: 14px;
  border: 1px solid #dcdfe6;
  border-left-width: 4px;
  border-radius: 6px;
  background: #fff;
}

.indicator-record.priority-高 { border-left-color: #f56c6c; }
.indicator-record.priority-中 { border-left-color: #e6a23c; }
.indicator-record.priority-低 { border-left-color: #909399; }

.record-header {
  justify-content: space-between;
  gap: 16px;
}

.record-title {
  flex-wrap: wrap;
  gap: 8px;
  min-width: 0;
}

.record-title h4 {
  margin: 0 4px 0 0;
  font-size: 16px;
}

.indicator-id {
  color: #909399;
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 13px;
}

.closed-loop-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  margin-top: 16px;
  border-block: 1px solid #ebeef5;
}

.closed-loop-grid > div {
  padding: 14px 16px 14px 0;
}

.closed-loop-grid > div + div {
  padding-left: 16px;
  border-left: 1px solid #ebeef5;
}

.field-label,
.source-refs > span,
.confirmation-question span {
  color: #909399;
  font-size: 13px;
}

.closed-loop-grid p,
.confirmation-question p {
  margin: 6px 0 0;
  color: #303133;
  line-height: 1.65;
}

.confirmation-question {
  display: flex;
  gap: 10px;
  padding: 12px 14px;
  margin-top: 14px;
  background: #fdf6ec;
  border-radius: 4px;
}

.confirmation-question .el-icon {
  flex-shrink: 0;
  margin-top: 3px;
  color: #e6a23c;
}

.record-footer {
  justify-content: space-between;
  gap: 16px;
  margin-top: 14px;
}

.source-refs {
  align-items: center;
}

.confirmed-detail {
  gap: 8px;
  padding-top: 12px;
  margin-top: 12px;
  border-top: 1px dashed #c0c4cc;
  color: #606266;
  font-size: 13px;
}

.confirmed-detail .el-icon {
  color: #67c23a;
}

.confirmation-comments {
  padding-left: 8px;
  border-left: 1px solid #dcdfe6;
  white-space: pre-wrap;
}

.dialog-indicator {
  padding: 12px 14px;
  margin-bottom: 18px;
  border-left: 4px solid #e6a23c;
  background: #f5f7fa;
}

.dialog-indicator span {
  margin-right: 8px;
  color: #909399;
  font-size: 13px;
}

.dialog-indicator p {
  margin: 8px 0 0;
  color: #606266;
  line-height: 1.6;
}

@media (max-width: 900px) {
  .basis-grid,
  .closed-loop-grid {
    grid-template-columns: 1fr;
  }

  .basis-column + .basis-column,
  .closed-loop-grid > div + div {
    padding-left: 0;
    border-left: 0;
  }

  .basis-column + .basis-column {
    padding-top: 14px;
    border-top: 1px solid #ebeef5;
  }

  .closed-loop-grid > div + div {
    border-top: 1px solid #ebeef5;
  }
}

@media (max-width: 640px) {
  .page-header,
  .section-toolbar,
  .record-header,
  .record-footer {
    align-items: flex-start;
    flex-direction: column;
  }

  .statistics-band {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .statistics-band > div {
    border-bottom: 1px solid #ebeef5;
  }

  .filters {
    width: 100%;
    flex-wrap: wrap;
  }

  .record-footer .el-button {
    width: 100%;
  }
}
</style>
