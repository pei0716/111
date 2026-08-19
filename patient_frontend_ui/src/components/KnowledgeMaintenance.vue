<template>
  <section class="knowledge-panel">
    <div class="toolbar">
      <div class="filters">
        <el-input v-model="keyword" clearable placeholder="搜索标题、内容或标签" :prefix-icon="Search" />
        <el-select v-model="dimension" clearable placeholder="全部维度" style="width: 150px">
          <el-option v-for="item in dimensions" :key="item" :label="item" :value="item" />
        </el-select>
      </div>
      <div class="toolbar-actions">
        <span class="count">共 {{ filtered_documents.length }} 条</span>
        <el-button :icon="Refresh" :loading="loading" @click="load">刷新</el-button>
        <el-button type="primary" :icon="Plus" @click="openCreate">新增条目</el-button>
      </div>
    </div>

    <el-alert
      title="规则引用中的条目不可删除，编辑会立即影响后续模块二分析。保存前会自动生成 knowledge.json.bak。"
      type="info"
      :closable="false"
      show-icon
    />
    <el-table v-loading="loading" :data="filtered_documents" stripe class="knowledge-table" empty-text="暂无知识条目">
      <el-table-column prop="id" label="ID" width="170" show-overflow-tooltip />
      <el-table-column prop="title" label="标题" min-width="190" show-overflow-tooltip />
      <el-table-column prop="dimension" label="维度" width="100" />
      <el-table-column label="标签" min-width="180">
        <template #default="scope"><div class="tags"><el-tag v-for="tag in scope.row.tags" :key="tag" size="small" effect="plain">{{ tag }}</el-tag></div></template>
      </el-table-column>
      <el-table-column prop="version" label="版本" width="80" />
      <el-table-column label="规则引用" width="105">
        <template #default="scope"><el-tag :type="scope.row.referenced ? 'warning' : 'info'" size="small">{{ scope.row.referenced ? `${scope.row.reference_count || 0} 条规则` : '未引用' }}</el-tag></template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="scope">
          <el-button link type="primary" @click="openEdit(scope.row)">编辑</el-button>
          <el-button v-if="!scope.row.referenced" link type="danger" @click="remove(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog_visible" :title="editing_id ? '编辑知识条目' : '新增知识条目'" width="680px" destroy-on-close>
      <el-form ref="form_ref" :model="form" :rules="form_rules" label-position="top">
        <el-form-item v-if="!editing_id" label="条目 ID" prop="id"><el-input v-model="form.id" placeholder="例如 KB-AIRWAY-004" /></el-form-item>
        <el-form-item v-else label="条目 ID"><el-input :model-value="editing_id" disabled /></el-form-item>
        <div class="form-grid">
          <el-form-item label="标题" prop="title"><el-input v-model="form.title" /></el-form-item>
          <el-form-item label="维度" prop="dimension"><el-input v-model="form.dimension" placeholder="例如 气道、循环" /></el-form-item>
          <el-form-item label="来源" prop="source"><el-input v-model="form.source" /></el-form-item>
          <el-form-item label="版本" prop="version"><el-input v-model="form.version" /></el-form-item>
        </div>
        <el-form-item label="标签（逗号分隔）" prop="tags_text"><el-input v-model="form.tags_text" /></el-form-item>
        <el-form-item label="知识内容" prop="content"><el-input v-model="form.content" type="textarea" :rows="8" maxlength="20000" show-word-limit /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dialog_visible = false">取消</el-button><el-button type="primary" :loading="saving" @click="save">保存</el-button></template>
    </el-dialog>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Refresh, Search } from '@element-plus/icons-vue'
import { ManagementService } from '@/services/management'
import type { KnowledgeDocument, KnowledgeDocumentPayload } from '@/types'

const loading = ref(false)
const saving = ref(false)
const keyword = ref('')
const dimension = ref('')
const documents = ref<KnowledgeDocument[]>([])
const dimensions = ref<string[]>([])
const dialog_visible = ref(false)
const editing_id = ref('')
const form_ref = ref<FormInstance>()
const form = reactive({ id: '', title: '', content: '', tags_text: '', dimension: '', source: '', version: '1.0' })
const form_rules: FormRules = {
  id: [{ required: true, message: '请输入条目 ID', trigger: 'blur' }],
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  dimension: [{ required: true, message: '请输入维度', trigger: 'blur' }],
  source: [{ required: true, message: '请输入来源', trigger: 'blur' }],
  version: [{ required: true, message: '请输入版本', trigger: 'blur' }],
  tags_text: [{ required: true, message: '至少填写一个标签', trigger: 'blur' }],
  content: [{ required: true, message: '请输入知识内容', trigger: 'blur' }],
}

const filtered_documents = computed(() => {
  const query = keyword.value.trim().toLowerCase()
  return documents.value.filter((item) => {
    const matches_dimension = !dimension.value || item.dimension === dimension.value
    const text = [item.id, item.title, item.content, item.source, ...item.tags].join(' ').toLowerCase()
    return matches_dimension && (!query || text.includes(query))
  })
})

const load = async () => {
  try {
    loading.value = true
    const response = await ManagementService.listKnowledge()
    documents.value = response.documents
    dimensions.value = response.dimensions
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '知识库加载失败')
  } finally { loading.value = false }
}

const resetForm = () => Object.assign(form, { id: '', title: '', content: '', tags_text: '', dimension: '', source: '', version: '1.0' })
const openCreate = () => { resetForm(); editing_id.value = ''; dialog_visible.value = true }
const openEdit = (item: KnowledgeDocument) => {
  Object.assign(form, { id: item.id, title: item.title, content: item.content, tags_text: item.tags.join('，'), dimension: item.dimension, source: item.source, version: item.version })
  editing_id.value = item.id
  dialog_visible.value = true
}

const save = async () => {
  if (!(await form_ref.value?.validate().catch(() => false))) return
  const payload: KnowledgeDocumentPayload = { title: form.title.trim(), content: form.content.trim(), tags: form.tags_text.split(/[,，]/).map((item) => item.trim()).filter(Boolean), dimension: form.dimension.trim(), source: form.source.trim(), version: form.version.trim() }
  try {
    saving.value = true
    const response = editing_id.value ? await ManagementService.updateKnowledge(editing_id.value, payload) : await ManagementService.createKnowledge({ id: form.id.trim(), ...payload })
    const index = documents.value.findIndex((item) => item.id === response.document.id)
    if (index >= 0) documents.value[index] = response.document
    else documents.value.unshift(response.document)
    if (!dimensions.value.includes(response.document.dimension)) dimensions.value.push(response.document.dimension)
    dialog_visible.value = false
    ElMessage.success('知识条目已保存')
  } catch (error) { ElMessage.error(error instanceof Error ? error.message : '知识条目保存失败')
  } finally { saving.value = false }
}

const remove = async (item: KnowledgeDocument) => {
  try {
    await ElMessageBox.confirm(`确定删除“${item.title}”吗？`, '删除知识条目', { type: 'warning' })
    await ManagementService.deleteKnowledge(item.id)
    documents.value = documents.value.filter((entry) => entry.id !== item.id)
    ElMessage.success('知识条目已删除')
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(error instanceof Error ? error.message : '知识条目删除失败')
  }
}

onMounted(load)
</script>

<style scoped>
.knowledge-panel{padding-top:18px}.toolbar{display:flex;justify-content:space-between;gap:16px;align-items:center;margin-bottom:14px}.filters,.toolbar-actions,.tags{display:flex;align-items:center;gap:8px}.filters{flex:1;max-width:620px}.toolbar-actions{white-space:nowrap}.count{color:#606266;font-size:13px}.knowledge-table{margin-top:14px}.tags{flex-wrap:wrap}.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 16px}@media(max-width:760px){.toolbar{align-items:stretch;flex-direction:column}.filters{max-width:none}.toolbar-actions{justify-content:space-between}.form-grid{grid-template-columns:1fr}}
</style>
