<template>
  <div class="plan-view">
    <el-empty v-if="!anesthesia_plan" description="暂无麻醉方案辅助推荐">
      <input
        ref="plan_json_input"
        class="json-file-input"
        type="file"
        accept=".json,application/json"
        @change="handlePlanJsonSelected"
      />
      <el-button type="primary" :loading="is_importing" @click="openPlanJsonPicker">
        <el-icon><Upload /></el-icon>
        上传文件
      </el-button>
    </el-empty>

    <template v-else>
      <div class="plan-header">
        <div>
          <div class="title-row">
            <h2>个体化麻醉方案</h2>
            <el-tag type="warning" effect="dark">辅助推荐</el-tag>
            <el-tag :type="review_status_type">{{ review_status_text }}</el-tag>
          </div>
          <div class="patient-context">
            <span>{{ anesthesia_plan.patient_context.surgery_name || '手术类型待确认' }}</span>
            <el-divider direction="vertical" />
            <span>ASA {{ anesthesia_plan.patient_context.asa_class || '待确认' }}</span>
            <el-divider direction="vertical" />
            <span>总体风险 {{ anesthesia_plan.patient_context.overall_risk_level || '待确认' }}</span>
          </div>
        </div>
        <el-button @click="router.push('/doctor/result')">
          <el-icon><Back /></el-icon>
          风险画像
        </el-button>
      </div>

      <el-alert
        class="recommendation-alert"
        title="本方案为辅助推荐，须经麻醉医生审核后使用"
        type="warning"
        :closable="false"
        show-icon
      >
        {{ anesthesia_plan.disclaimer }}
      </el-alert>

      <section class="summary-band">
        <h3>方案摘要</h3>
        <p>{{ anesthesia_plan.summary }}</p>
      </section>

      <section v-if="anesthesia_plan.review_focus.length" class="review-focus">
        <div class="focus-title">
          <el-icon><View /></el-icon>
          <span>审核重点</span>
        </div>
        <ul>
          <li v-for="focus in anesthesia_plan.review_focus" :key="focus">{{ focus }}</li>
        </ul>
      </section>

      <section
        v-for="section in displayed_sections"
        :key="section.key"
        class="plan-section"
      >
        <div class="section-heading">
          <el-icon><component :is="section.icon" /></el-icon>
          <div>
            <h3>{{ section.label }}</h3>
            <span>{{ section.items.length }} 项辅助建议</span>
          </div>
        </div>

        <div class="recommendation-list">
          <article v-for="item in section.items" :key="item.title" class="recommendation-item">
            <div class="item-header">
              <h4>{{ item.title }}</h4>
              <el-tag :type="priority_type[item.priority]" size="small">
                {{ item.priority }}优先级
              </el-tag>
            </div>
            <p class="recommendation-text">{{ item.recommendation }}</p>
            <dl class="item-details">
              <div>
                <dt>推荐依据</dt>
                <dd>{{ item.rationale }}</dd>
              </div>
              <div v-if="item.cautions.length">
                <dt>注意事项</dt>
                <dd>
                  <ul>
                    <li v-for="caution in item.cautions" :key="caution">{{ caution }}</li>
                  </ul>
                </dd>
              </div>
            </dl>
            <div v-if="item.related_risks.length" class="risk-links">
              <span>关联风险</span>
              <el-tag v-for="risk in item.related_risks" :key="risk" size="small" type="info">
                {{ risk }}
              </el-tag>
            </div>
          </article>
        </div>
      </section>

      <section class="review-panel">
        <div class="review-copy">
          <div class="review-title">
            <el-icon><DocumentChecked /></el-icon>
            <h3>麻醉医生审核</h3>
          </div>
          <template v-if="anesthesia_plan.review.status === 'pending'">
            <p>当前方案尚未审核，不应作为正式麻醉方案使用。</p>
          </template>
          <template v-else>
            <p>
              {{ anesthesia_plan.review.reviewer_name }} · {{ formatted_review_time }}
            </p>
            <p v-if="anesthesia_plan.review.comments" class="review-comments">
              {{ anesthesia_plan.review.comments }}
            </p>
          </template>
        </div>
        <div class="review-actions">
          <el-button :icon="EditPen" @click="openReview('revision_required')">需修改</el-button>
          <el-button type="success" :icon="CircleCheck" @click="openReview('approved')">
            审核通过
          </el-button>
        </div>
      </section>
    </template>

    <el-dialog v-model="review_dialog_visible" title="麻醉方案审核" width="520px">
      <el-form label-position="top">
        <el-form-item label="审核结论">
          <el-radio-group v-model="review_form.decision">
            <el-radio-button value="approved">审核通过</el-radio-button>
            <el-radio-button value="revision_required">需修改</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="审核医生">
          <el-input v-model="review_form.reviewer_name" maxlength="40" />
        </el-form-item>
        <el-form-item label="工号（选填）">
          <el-input v-model="review_form.reviewer_id" maxlength="40" />
        </el-form-item>
        <el-form-item :label="review_form.decision === 'revision_required' ? '修改意见' : '审核意见（选填）'">
          <el-input
            v-model="review_form.comments"
            type="textarea"
            :rows="4"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="review_dialog_visible = false">取消</el-button>
        <el-button type="primary" :loading="review_submitting" @click="submitReview">
          提交审核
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
  Checked,
  CircleCheck,
  DocumentChecked,
  EditPen,
  Monitor,
  MoonNight,
  Operation,
  Tickets,
  Upload,
  View
} from '@element-plus/icons-vue'
import { AnalysisService } from '@/services/analysis'
import { useAnalysisStore } from '@/stores/analysis'
import type { RecommendationPriority, ReviewDecision } from '@/types'
import { isAnesthesiaPlanRecommendation, readLocalJson } from '@/utils/resultJson'

const router = useRouter()
const analysis_store = useAnalysisStore()
const anesthesia_plan = computed(() => analysis_store.anesthesia_plan)
const plan_json_input = ref<HTMLInputElement>()
const is_importing = ref(false)

const openPlanJsonPicker = () => {
  plan_json_input.value?.click()
}

const handlePlanJsonSelected = async (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return

  try {
    is_importing.value = true
    const payload = await readLocalJson(file)
    if (!isAnesthesiaPlanRecommendation(payload)) {
      throw new Error('文件不是有效的 anesthesia_plan_recommendation.json')
    }
    analysis_store.setTaskId('')
    analysis_store.setAnesthesiaPlan(payload)
    ElMessage.success('麻醉方案已载入')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '麻醉方案载入失败')
  } finally {
    is_importing.value = false
  }
}

const section_definitions = [
  { key: 'anesthesia_method', label: '麻醉方式', icon: Operation },
  { key: 'monitoring', label: '监测项目', icon: Monitor },
  { key: 'preoperative_preparation', label: '术前准备', icon: Checked },
  { key: 'medication_considerations', label: '围术期用药注意事项', icon: Tickets },
  { key: 'postoperative_analgesia', label: '术后镇痛建议', icon: MoonNight }
]

const displayed_sections = computed(() => section_definitions.map((definition) => ({
  ...definition,
  items: anesthesia_plan.value?.sections[definition.key]?.items || []
})))

const priority_type: Record<RecommendationPriority, 'danger' | 'warning' | 'info'> = {
  高: 'danger',
  中: 'warning',
  低: 'info'
}

const review_status_text = computed(() => {
  const status = anesthesia_plan.value?.review.status
  if (status === 'approved') return '已审核通过'
  if (status === 'revision_required') return '需修改'
  return '待审核'
})

const review_status_type = computed(() => {
  const status = anesthesia_plan.value?.review.status
  if (status === 'approved') return 'success'
  if (status === 'revision_required') return 'danger'
  return 'info'
})

const formatted_review_time = computed(() => {
  const value = anesthesia_plan.value?.review.reviewed_at
  return value ? new Date(value).toLocaleString('zh-CN', { hour12: false }) : ''
})

const review_dialog_visible = ref(false)
const review_submitting = ref(false)
const review_form = reactive({
  decision: 'approved' as ReviewDecision,
  reviewer_name: '',
  reviewer_id: '',
  comments: ''
})

const openReview = (decision: ReviewDecision) => {
  review_form.decision = decision
  review_form.reviewer_name = anesthesia_plan.value?.review.reviewer_name || ''
  review_form.reviewer_id = anesthesia_plan.value?.review.reviewer_id || ''
  review_form.comments = anesthesia_plan.value?.review.comments || ''
  review_dialog_visible.value = true
}

const submitReview = async () => {
  if (!review_form.reviewer_name.trim()) {
    ElMessage.warning('请填写审核医生姓名')
    return
  }
  if (review_form.decision === 'revision_required' && !review_form.comments.trim()) {
    ElMessage.warning('请填写需要修改的内容')
    return
  }
  if (!analysis_store.task_id) {
    if (!anesthesia_plan.value) return
    analysis_store.setAnesthesiaPlan({
      ...anesthesia_plan.value,
      review: {
        status: review_form.decision === 'approved' ? 'approved' : 'revision_required',
        decision: review_form.decision,
        reviewer_name: review_form.reviewer_name.trim(),
        reviewer_id: review_form.reviewer_id.trim() || null,
        comments: review_form.comments.trim() || null,
        reviewed_at: new Date().toISOString()
      }
    })
    review_dialog_visible.value = false
    ElMessage.success('本地审核状态已更新')
    return
  }

  try {
    review_submitting.value = true
    const response = await AnalysisService.reviewAnesthesiaPlan(analysis_store.task_id, {
      reviewer_name: review_form.reviewer_name.trim(),
      reviewer_id: review_form.reviewer_id.trim() || undefined,
      decision: review_form.decision,
      comments: review_form.comments.trim() || undefined
    })
    analysis_store.setAnesthesiaPlan(response.anesthesia_plan)
    review_dialog_visible.value = false
    ElMessage.success(review_form.decision === 'approved' ? '审核已通过' : '修改意见已提交')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '审核提交失败')
  } finally {
    review_submitting.value = false
  }
}
</script>

<style scoped>
.plan-view {
  max-width: 1200px;
  margin: 0 auto;
}

.json-file-input {
  display: none;
}

.plan-header,
.title-row,
.patient-context,
.section-heading,
.item-header,
.risk-links,
.review-panel,
.review-title,
.review-actions {
  display: flex;
  align-items: center;
}

.plan-header {
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 20px;
}

.title-row {
  gap: 10px;
  flex-wrap: wrap;
}

.title-row h2 {
  font-size: 24px;
  margin: 0;
}

.patient-context {
  gap: 8px;
  margin-top: 10px;
  color: #606266;
  flex-wrap: wrap;
}

.recommendation-alert {
  margin-bottom: 24px;
}

.summary-band {
  padding: 18px 0 22px;
  border-bottom: 1px solid #dcdfe6;
}

.summary-band h3,
.plan-section h3,
.review-panel h3 {
  margin: 0;
  font-size: 18px;
}

.summary-band p {
  margin: 10px 0 0;
  color: #303133;
  line-height: 1.8;
}

.review-focus {
  margin: 20px 0 4px;
  padding: 14px 18px;
  border-left: 4px solid #e6a23c;
  background: #fdf6ec;
}

.focus-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.review-focus ul {
  margin: 10px 0 0 22px;
  color: #606266;
  line-height: 1.7;
}

.plan-section {
  padding: 26px 0;
  border-bottom: 1px solid #dcdfe6;
}

.section-heading {
  gap: 12px;
  margin-bottom: 16px;
}

.section-heading > .el-icon {
  width: 38px;
  height: 38px;
  border-radius: 6px;
  background: #ecf5ff;
  color: #409eff;
  font-size: 20px;
}

.section-heading span {
  display: block;
  margin-top: 3px;
  color: #909399;
  font-size: 13px;
}

.recommendation-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.recommendation-item {
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  padding: 16px;
  background: #fff;
}

.item-header {
  justify-content: space-between;
  gap: 12px;
}

.item-header h4 {
  margin: 0;
  font-size: 16px;
}

.recommendation-text {
  margin: 12px 0;
  line-height: 1.7;
  color: #303133;
}

.item-details > div + div {
  margin-top: 10px;
}

.item-details dt {
  color: #909399;
  font-size: 13px;
  margin-bottom: 4px;
}

.item-details dd {
  margin: 0;
  color: #606266;
  line-height: 1.6;
}

.item-details ul {
  margin-left: 18px;
}

.risk-links {
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 14px;
}

.risk-links > span {
  color: #909399;
  font-size: 13px;
  margin-right: 2px;
}

.review-panel {
  justify-content: space-between;
  gap: 24px;
  margin-top: 28px;
  padding: 20px;
  border: 1px solid #c6e2ff;
  border-radius: 6px;
  background: #ecf5ff;
}

.review-title {
  gap: 8px;
}

.review-copy p {
  margin: 8px 0 0;
  color: #606266;
}

.review-comments {
  white-space: pre-wrap;
}

.review-actions {
  gap: 10px;
  flex-shrink: 0;
}

@media (max-width: 900px) {
  .recommendation-list {
    grid-template-columns: 1fr;
  }

  .review-panel {
    align-items: flex-start;
    flex-direction: column;
  }
}

@media (max-width: 640px) {
  .plan-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .review-actions {
    width: 100%;
  }

  .review-actions .el-button {
    flex: 1;
  }
}
</style>
