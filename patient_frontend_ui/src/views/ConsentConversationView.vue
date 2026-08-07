<template>
  <div class="conversation-view">
    <el-empty v-if="!conversation" description="暂无麻醉知情谈话辅助内容">
      <input
        ref="conversation_json_input"
        class="json-file-input"
        type="file"
        accept=".json,application/json"
        @change="handleJsonSelected"
      />
      <el-button
        type="primary"
        :loading="is_importing"
        @click="conversation_json_input?.click()"
      >
        <el-icon><Upload /></el-icon>
        上传谈话文件
      </el-button>
    </el-empty>

    <template v-else>
      <header class="page-header">
        <div>
          <div class="title-row">
            <h2>麻醉知情谈话</h2>
            <el-tag type="warning" effect="dark">知情谈话辅助</el-tag>
            <el-tag :type="workflow_tag_type">{{ workflow_text }}</el-tag>
            <span class="version">v{{ conversation.workflow.version }}</span>
          </div>
          <div class="patient-context">
            <span>{{ conversation.patient_context.surgery_name || '手术类型待确认' }}</span>
            <el-divider direction="vertical" />
            <span>ASA {{ conversation.patient_context.asa_class || '待确认' }}</span>
            <template v-if="conversation.patient_context.anesthesia_methods.length">
              <el-divider direction="vertical" />
              <span>{{ conversation.patient_context.anesthesia_methods.join('、') }}</span>
            </template>
          </div>
        </div>
        <el-button @click="router.push('/doctor/plan-risk')">
          <el-icon><Back /></el-icon>
          方案风险审核
        </el-button>
      </header>

      <el-alert
        class="positioning-alert"
        title="本内容不能代替实际沟通和法定知情同意文书"
        type="warning"
        :closable="false"
        show-icon
      >
        {{ conversation.disclaimer }}
      </el-alert>

      <section class="workflow-band">
        <el-steps :active="workflow_step" finish-status="success" align-center>
          <el-step title="医生编辑" :description="edit_description" />
          <el-step title="医生确认" :description="confirm_description" />
          <el-step title="完成归档" :description="archive_description" />
        </el-steps>
      </section>

      <div class="action-bar">
        <el-segmented
          v-model="display_mode"
          :options="display_options"
          aria-label="谈话版本"
        />
        <div class="document-actions">
          <el-button
            :icon="EditPen"
            :disabled="conversation.workflow.status === 'archived'"
            @click="openEdit"
          >
            编辑内容
          </el-button>
          <el-button
            type="success"
            :icon="CircleCheck"
            :disabled="conversation.workflow.status === 'archived'"
            @click="openWorkflowAction('confirm')"
          >
            医生确认
          </el-button>
          <el-button
            type="primary"
            :icon="FolderChecked"
            :disabled="conversation.workflow.status !== 'confirmed'"
            @click="openWorkflowAction('archive')"
          >
            归档
          </el-button>
        </div>
      </div>

      <section class="summary-section">
        <h3>个体化谈话重点</h3>
        <p>{{ conversation.summary }}</p>
        <div class="opening-statement">
          <span>建议开场</span>
          <p>{{ conversation.opening_statement }}</p>
        </div>
      </section>

      <section
        v-for="(section, section_index) in conversation.conversation_sections"
        :key="section.key"
        class="conversation-section"
      >
        <div class="section-heading">
          <span>{{ String(section_index + 1).padStart(2, '0') }}</span>
          <div>
            <h3>{{ section.label }}</h3>
            <small>{{ section.items.length }} 个谈话主题</small>
          </div>
        </div>

        <div class="topic-list">
          <article v-for="item in section.items" :key="item.id" class="topic-item">
            <div class="topic-heading">
              <h4>{{ item.topic }}</h4>
              <span>{{ item.id }}</span>
            </div>
            <div class="talk-copy" :class="display_mode">
              <div class="copy-label">
                <el-icon><component :is="display_mode === 'plain' ? ChatLineSquare : FirstAidKit" /></el-icon>
                {{ display_mode === 'plain' ? '对患者通俗解释' : '医生专业核对' }}
              </div>
              <p>
                {{ display_mode === 'plain' ? item.plain_language_version : item.professional_version }}
              </p>
            </div>
            <div class="discussion-points">
              <span>沟通确认要点</span>
              <ul>
                <li v-for="point in item.discussion_points" :key="point">{{ point }}</li>
              </ul>
            </div>
            <div class="source-refs">
              <span>内容依据</span>
              <el-tag v-for="source in item.source_refs" :key="source" size="small" type="info">
                {{ source }}
              </el-tag>
            </div>
          </article>
        </div>
      </section>

      <section class="closing-section">
        <div class="closing-title">
          <el-icon><Select /></el-icon>
          <h3>谈话结束确认</h3>
        </div>
        <el-checkbox
          v-for="item in conversation.closing_checklist"
          :key="item"
          :label="item"
          disabled
        >
          {{ item }}
        </el-checkbox>
      </section>

      <section v-if="conversation.workflow.status !== 'draft'" class="audit-trail">
        <el-icon><DocumentChecked /></el-icon>
        <div>
          <strong>{{ workflow_text }}</strong>
          <p v-if="conversation.workflow.confirmed_by">
            确认医生：{{ conversation.workflow.confirmed_by }} ·
            {{ formatTime(conversation.workflow.confirmed_at) }}
          </p>
          <p v-if="conversation.workflow.confirmation_comments">
            {{ conversation.workflow.confirmation_comments }}
          </p>
          <p v-if="conversation.workflow.archived_by">
            归档操作人：{{ conversation.workflow.archived_by }} ·
            {{ formatTime(conversation.workflow.archived_at) }}
          </p>
        </div>
      </section>
    </template>

    <el-drawer
      v-model="edit_drawer_visible"
      title="编辑麻醉知情谈话内容"
      size="76%"
      :close-on-click-modal="false"
    >
      <template v-if="editing_document">
        <el-alert
          title="保存编辑后，当前版本将回到草稿状态并需要重新确认"
          type="info"
          :closable="false"
          show-icon
        />
        <el-form class="edit-form" label-position="top">
          <div class="editor-fields">
            <el-form-item label="编辑医生">
              <el-input v-model="edit_identity.name" maxlength="40" />
            </el-form-item>
            <el-form-item label="工号（选填）">
              <el-input v-model="edit_identity.id" maxlength="40" />
            </el-form-item>
          </div>
          <el-form-item label="谈话重点摘要">
            <el-input v-model="editing_document.summary" type="textarea" :rows="3" />
          </el-form-item>
          <el-form-item label="建议开场">
            <el-input v-model="editing_document.opening_statement" type="textarea" :rows="3" />
          </el-form-item>

          <section
            v-for="section in editing_document.conversation_sections"
            :key="section.key"
            class="edit-section"
          >
            <h3>{{ section.label }}</h3>
            <div v-for="item in section.items" :key="item.id" class="edit-item">
              <el-form-item label="谈话主题">
                <el-input v-model="item.topic" />
              </el-form-item>
              <div class="version-edit-grid">
                <el-form-item label="专业版本">
                  <el-input v-model="item.professional_version" type="textarea" :rows="5" />
                </el-form-item>
                <el-form-item label="通俗解释版本">
                  <el-input v-model="item.plain_language_version" type="textarea" :rows="5" />
                </el-form-item>
              </div>
              <el-form-item label="沟通确认要点">
                <div class="editable-list">
                  <div v-for="(_point, point_index) in item.discussion_points" :key="point_index">
                    <el-input v-model="item.discussion_points[point_index]" />
                    <el-tooltip content="删除要点">
                      <el-button
                        circle
                        :icon="Delete"
                        :disabled="item.discussion_points.length === 1"
                        @click="item.discussion_points.splice(point_index, 1)"
                      />
                    </el-tooltip>
                  </div>
                  <el-button text type="primary" :icon="Plus" @click="item.discussion_points.push('')">
                    添加要点
                  </el-button>
                </div>
              </el-form-item>
            </div>
          </section>

          <el-form-item label="谈话结束确认清单">
            <div class="editable-list">
              <div
                v-for="(_item, checklist_index) in editing_document.closing_checklist"
                :key="checklist_index"
              >
                <el-input v-model="editing_document.closing_checklist[checklist_index]" />
                <el-tooltip content="删除确认项">
                  <el-button
                    circle
                    :icon="Delete"
                    :disabled="editing_document.closing_checklist.length === 1"
                    @click="editing_document.closing_checklist.splice(checklist_index, 1)"
                  />
                </el-tooltip>
              </div>
              <el-button
                text
                type="primary"
                :icon="Plus"
                @click="editing_document.closing_checklist.push('')"
              >
                添加确认项
              </el-button>
            </div>
          </el-form-item>
        </el-form>
      </template>
      <template #footer>
        <el-button @click="edit_drawer_visible = false">取消</el-button>
        <el-button type="primary" :loading="workflow_submitting" @click="saveEdit">
          保存为新版本
        </el-button>
      </template>
    </el-drawer>

    <el-dialog
      v-model="workflow_dialog_visible"
      :title="workflow_action === 'confirm' ? '医生确认谈话内容' : '归档谈话内容'"
      width="520px"
    >
      <el-alert
        v-if="workflow_action === 'archive'"
        title="归档后将不能继续编辑或重复确认"
        type="warning"
        :closable="false"
        show-icon
      />
      <el-form class="workflow-form" label-position="top">
        <el-form-item :label="workflow_action === 'confirm' ? '确认医生' : '归档操作人'">
          <el-input v-model="workflow_identity.name" maxlength="40" />
        </el-form-item>
        <el-form-item label="工号（选填）">
          <el-input v-model="workflow_identity.id" maxlength="40" />
        </el-form-item>
        <el-form-item v-if="workflow_action === 'confirm'" label="确认意见（选填）">
          <el-input
            v-model="workflow_identity.comments"
            type="textarea"
            :rows="4"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="workflow_dialog_visible = false">取消</el-button>
        <el-button
          :type="workflow_action === 'confirm' ? 'success' : 'primary'"
          :loading="workflow_submitting"
          @click="submitWorkflowAction"
        >
          {{ workflow_action === 'confirm' ? '确认当前版本' : '确认归档' }}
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
  ChatLineSquare,
  CircleCheck,
  Delete,
  DocumentChecked,
  EditPen,
  FirstAidKit,
  FolderChecked,
  Plus,
  Select,
  Upload
} from '@element-plus/icons-vue'
import { AnalysisService } from '@/services/analysis'
import { useAnalysisStore } from '@/stores/analysis'
import type { ConsentConversation, ConversationWorkflowStatus } from '@/types'
import { isConsentConversation, readLocalJson } from '@/utils/resultJson'

const router = useRouter()
const analysis_store = useAnalysisStore()
const conversation = computed(() => analysis_store.consent_conversation)
const conversation_json_input = ref<HTMLInputElement>()
const is_importing = ref(false)
const display_mode = ref<'professional' | 'plain'>('plain')
const display_options = [
  { label: '专业版', value: 'professional' },
  { label: '通俗版', value: 'plain' }
]

const workflow_text_map: Record<ConversationWorkflowStatus, string> = {
  draft: '待医生确认',
  confirmed: '医生已确认',
  archived: '已归档'
}
const workflow_text = computed(() => workflow_text_map[conversation.value?.workflow.status || 'draft'])
const workflow_tag_type = computed(() => {
  const status = conversation.value?.workflow.status
  if (status === 'archived') return 'info'
  if (status === 'confirmed') return 'success'
  return 'warning'
})
const workflow_step = computed(() => {
  if (conversation.value?.workflow.status === 'archived') return 3
  if (conversation.value?.workflow.status === 'confirmed') return 1
  return 0
})
const edit_description = computed(() => {
  const workflow = conversation.value?.workflow
  return workflow?.editor_name ? `${workflow.editor_name} · v${workflow.version}` : `当前 v${workflow?.version || 1}`
})
const confirm_description = computed(() => conversation.value?.workflow.confirmed_by || '待确认')
const archive_description = computed(() => conversation.value?.workflow.archived_by || '待归档')

const handleJsonSelected = async (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  try {
    is_importing.value = true
    const payload = await readLocalJson(file)
    if (!isConsentConversation(payload)) {
      throw new Error('文件不是有效的 anesthesia_consent_conversation.json')
    }
    analysis_store.setTaskId('')
    analysis_store.setConsentConversation(payload)
    ElMessage.success('麻醉知情谈话辅助内容已载入')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '谈话内容载入失败')
  } finally {
    is_importing.value = false
  }
}

const edit_drawer_visible = ref(false)
const editing_document = ref<ConsentConversation>()
const edit_identity = reactive({ name: '', id: '' })
const workflow_submitting = ref(false)

const cloneConversation = (value: ConsentConversation): ConsentConversation => (
  JSON.parse(JSON.stringify(value)) as ConsentConversation
)

const openEdit = () => {
  if (!conversation.value || conversation.value.workflow.status === 'archived') return
  editing_document.value = cloneConversation(conversation.value)
  edit_identity.name = conversation.value.workflow.editor_name || ''
  edit_identity.id = conversation.value.workflow.editor_id || ''
  edit_drawer_visible.value = true
}

const validateEditingDocument = (document: ConsentConversation) => {
  if (!edit_identity.name.trim()) return '请填写编辑医生姓名'
  if (!document.summary.trim() || !document.opening_statement.trim()) return '摘要和建议开场不能为空'
  for (const section of document.conversation_sections) {
    for (const item of section.items) {
      if (!item.topic.trim() || !item.professional_version.trim() || !item.plain_language_version.trim()) {
        return `请完整填写“${item.topic || item.id}”的专业版本和通俗版本`
      }
      if (item.discussion_points.some((point) => !point.trim())) return '沟通确认要点不能为空'
    }
  }
  if (document.closing_checklist.some((item) => !item.trim())) return '谈话结束确认项不能为空'
  return ''
}

const locallyEdited = (document: ConsentConversation): ConsentConversation => ({
  ...document,
  workflow: {
    ...document.workflow,
    status: 'draft',
    version: document.workflow.version + 1,
    edited_at: new Date().toISOString(),
    editor_name: edit_identity.name.trim(),
    editor_id: edit_identity.id.trim() || null,
    confirmed_at: null,
    confirmed_by: null,
    confirmer_id: null,
    confirmation_comments: null,
    archived_at: null,
    archived_by: null,
    archiver_id: null
  }
})

const saveEdit = async () => {
  if (!editing_document.value) return
  const validation_error = validateEditingDocument(editing_document.value)
  if (validation_error) {
    ElMessage.warning(validation_error)
    return
  }

  if (!analysis_store.task_id) {
    analysis_store.setConsentConversation(locallyEdited(editing_document.value))
    edit_drawer_visible.value = false
    ElMessage.success('本地谈话内容已保存为新版本')
    return
  }

  try {
    workflow_submitting.value = true
    const response = await AnalysisService.editConsentConversation(analysis_store.task_id, {
      editor_name: edit_identity.name.trim(),
      editor_id: edit_identity.id.trim() || undefined,
      summary: editing_document.value.summary,
      opening_statement: editing_document.value.opening_statement,
      conversation_sections: editing_document.value.conversation_sections,
      closing_checklist: editing_document.value.closing_checklist
    })
    analysis_store.setConsentConversation(response.consent_conversation)
    edit_drawer_visible.value = false
    ElMessage.success('谈话内容已保存为新版本，请重新确认')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '谈话内容保存失败')
  } finally {
    workflow_submitting.value = false
  }
}

const workflow_dialog_visible = ref(false)
const workflow_action = ref<'confirm' | 'archive'>('confirm')
const workflow_identity = reactive({ name: '', id: '', comments: '' })

const openWorkflowAction = (action: 'confirm' | 'archive') => {
  if (!conversation.value) return
  workflow_action.value = action
  workflow_identity.name = action === 'confirm'
    ? conversation.value.workflow.confirmed_by || ''
    : conversation.value.workflow.archived_by || conversation.value.workflow.confirmed_by || ''
  workflow_identity.id = action === 'confirm'
    ? conversation.value.workflow.confirmer_id || ''
    : conversation.value.workflow.archiver_id || conversation.value.workflow.confirmer_id || ''
  workflow_identity.comments = conversation.value.workflow.confirmation_comments || ''
  workflow_dialog_visible.value = true
}

const localWorkflowUpdate = (
  current: ConsentConversation,
  action: 'confirm' | 'archive'
): ConsentConversation => {
  const now = new Date().toISOString()
  return {
    ...current,
    workflow: action === 'confirm' ? {
      ...current.workflow,
      status: 'confirmed',
      confirmed_at: now,
      confirmed_by: workflow_identity.name.trim(),
      confirmer_id: workflow_identity.id.trim() || null,
      confirmation_comments: workflow_identity.comments.trim() || null,
      archived_at: null,
      archived_by: null,
      archiver_id: null
    } : {
      ...current.workflow,
      status: 'archived',
      archived_at: now,
      archived_by: workflow_identity.name.trim(),
      archiver_id: workflow_identity.id.trim() || null
    }
  }
}

const submitWorkflowAction = async () => {
  if (!conversation.value) return
  if (!workflow_identity.name.trim()) {
    ElMessage.warning(workflow_action.value === 'confirm' ? '请填写确认医生姓名' : '请填写归档操作人姓名')
    return
  }

  if (!analysis_store.task_id) {
    analysis_store.setConsentConversation(
      localWorkflowUpdate(conversation.value, workflow_action.value)
    )
    workflow_dialog_visible.value = false
    ElMessage.success(workflow_action.value === 'confirm' ? '本地版本已确认' : '本地版本已归档')
    return
  }

  try {
    workflow_submitting.value = true
    const response = workflow_action.value === 'confirm'
      ? await AnalysisService.confirmConsentConversation(analysis_store.task_id, {
          reviewer_name: workflow_identity.name.trim(),
          reviewer_id: workflow_identity.id.trim() || undefined,
          comments: workflow_identity.comments.trim() || undefined
        })
      : await AnalysisService.archiveConsentConversation(analysis_store.task_id, {
          archiver_name: workflow_identity.name.trim(),
          archiver_id: workflow_identity.id.trim() || undefined
        })
    analysis_store.setConsentConversation(response.consent_conversation)
    workflow_dialog_visible.value = false
    ElMessage.success(workflow_action.value === 'confirm' ? '谈话内容已确认' : '谈话内容已归档')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '工作流操作失败')
  } finally {
    workflow_submitting.value = false
  }
}

const formatTime = (value?: string | null) => value
  ? new Date(value).toLocaleString('zh-CN', { hour12: false })
  : ''
</script>

<style scoped>
.conversation-view {
  max-width: 1240px;
  margin: 0 auto;
}

.json-file-input { display: none; }

.page-header,
.title-row,
.patient-context,
.action-bar,
.document-actions,
.section-heading,
.topic-heading,
.source-refs,
.closing-title,
.audit-trail,
.editor-fields {
  display: flex;
  align-items: center;
}

.page-header {
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 18px;
}

.title-row {
  flex-wrap: wrap;
  gap: 9px;
}

.title-row h2 {
  margin: 0;
  font-size: 24px;
}

.version {
  color: #909399;
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 13px;
}

.patient-context {
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 9px;
  color: #606266;
}

.positioning-alert { margin-bottom: 20px; }

.workflow-band {
  padding: 18px 0 22px;
  border-bottom: 1px solid #dcdfe6;
}

.action-bar {
  justify-content: space-between;
  gap: 18px;
  padding: 18px 0;
  border-bottom: 1px solid #dcdfe6;
}

.document-actions { gap: 10px; }

.summary-section,
.conversation-section,
.closing-section {
  padding: 24px 0;
  border-bottom: 1px solid #dcdfe6;
}

.summary-section h3,
.conversation-section h3,
.closing-section h3 {
  margin: 0;
  font-size: 18px;
}

.summary-section > p {
  margin: 10px 0 0;
  line-height: 1.8;
}

.opening-statement {
  padding: 14px 16px;
  margin-top: 16px;
  border-left: 4px solid #409eff;
  background: #ecf5ff;
}

.opening-statement span,
.discussion-points > span,
.source-refs > span {
  color: #909399;
  font-size: 13px;
}

.opening-statement p {
  margin: 6px 0 0;
  line-height: 1.7;
}

.section-heading {
  gap: 12px;
  margin-bottom: 16px;
}

.section-heading > span {
  color: #409eff;
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 20px;
}

.section-heading small {
  display: block;
  margin-top: 3px;
  color: #909399;
}

.topic-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.topic-item {
  padding: 16px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  background: #fff;
}

.topic-heading {
  justify-content: space-between;
  gap: 12px;
}

.topic-heading h4 { margin: 0; font-size: 16px; }
.topic-heading span { color: #909399; font-size: 12px; }

.talk-copy {
  padding: 13px 14px;
  margin-top: 13px;
  border-radius: 4px;
}

.talk-copy.plain { background: #f0f9eb; }
.talk-copy.professional { background: #f5f7fa; }

.copy-label {
  display: flex;
  align-items: center;
  gap: 7px;
  color: #606266;
  font-size: 13px;
  font-weight: 600;
}

.talk-copy p {
  margin: 7px 0 0;
  line-height: 1.75;
}

.discussion-points { margin-top: 14px; }
.discussion-points ul { margin: 7px 0 0 19px; color: #606266; line-height: 1.65; }

.source-refs {
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 13px;
}

.closing-title { gap: 8px; margin-bottom: 14px; }
.closing-title .el-icon { color: #67c23a; }
.closing-section :deep(.el-checkbox) { display: flex; margin: 8px 0; }
.closing-section :deep(.el-checkbox.is-disabled .el-checkbox__label) { color: #303133; }

.audit-trail {
  align-items: flex-start;
  gap: 12px;
  padding: 18px;
  margin-top: 24px;
  border: 1px solid #b3e19d;
  border-radius: 6px;
  background: #f0f9eb;
}

.audit-trail > .el-icon { margin-top: 2px; color: #67c23a; font-size: 20px; }
.audit-trail p { margin: 6px 0 0; color: #606266; }

.edit-form { margin-top: 18px; }
.editor-fields { gap: 16px; }
.editor-fields .el-form-item { flex: 1; }

.edit-section {
  padding: 20px 0;
  border-top: 1px solid #dcdfe6;
}

.edit-section > h3 { margin: 0 0 14px; font-size: 17px; }

.edit-item {
  padding: 16px;
  margin-bottom: 12px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
}

.version-edit-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.editable-list { width: 100%; }
.editable-list > div { display: flex; gap: 8px; margin-bottom: 8px; }
.workflow-form { margin-top: 16px; }

@media (max-width: 900px) {
  .topic-list,
  .version-edit-grid {
    grid-template-columns: 1fr;
  }

  .action-bar,
  .page-header {
    align-items: flex-start;
    flex-direction: column;
  }
}

@media (max-width: 640px) {
  .document-actions {
    width: 100%;
    align-items: stretch;
    flex-direction: column;
  }

  .editor-fields { align-items: stretch; flex-direction: column; gap: 0; }
}
</style>
