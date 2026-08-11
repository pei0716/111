<template>
  <div class="management-view">
    <header class="view-header">
      <div>
        <div class="title-row"><h2>病例数据管理</h2><el-tag type="warning" effect="dark">管理端</el-tag></div>
        <p>查看医生端分析病例，维护培训病例内容、决策点和评分规则。</p>
      </div>
      <el-button @click="router.push('/')"><el-icon><SwitchButton /></el-icon>切换工作空间</el-button>
    </header>

    <el-tabs v-model="active_tab" class="management-tabs">
      <el-tab-pane label="医生端病例" name="clinical">
        <el-alert title="临床病例当前为只读摘要" description="管理端不直接修改医生确认结论；完整病例内容受权限和脱敏策略控制。" type="info" :closable="false" show-icon />
        <el-button class="refresh-button" :loading="clinical_loading" :icon="Refresh" @click="loadClinicalCases">刷新病例</el-button>
        <el-table v-loading="clinical_loading" :data="clinical_cases" stripe class="data-table" empty-text="暂无已发起的分析病例">
          <el-table-column prop="task_id" label="任务 ID" min-width="230" show-overflow-tooltip />
          <el-table-column label="患者摘要" min-width="220"><template #default="scope"><strong>{{ scope.row.patient.surgery_name || '手术类型待确认' }}</strong><span class="secondary">{{ scope.row.patient.age || '--' }}岁 · {{ scope.row.patient.sex || '--' }} · {{ scope.row.patient.asa_class || '--' }}</span></template></el-table-column>
          <el-table-column label="状态" width="110"><template #default="scope"><el-tag :type="status_type[scope.row.status] || 'info'">{{ status_text[scope.row.status] || scope.row.status }}</el-tag></template></el-table-column>
          <el-table-column label="模块结果" min-width="210"><template #default="scope"><div class="result-tags"><el-tag size="small" :type="scope.row.has_anesthesia_plan ? 'success' : 'info'">方案 {{ scope.row.has_anesthesia_plan ? '已生成' : '未生成' }}</el-tag><el-tag size="small" :type="scope.row.has_plan_risk_analysis ? 'success' : 'info'">风险审核 {{ scope.row.has_plan_risk_analysis ? '已生成' : '未生成' }}</el-tag></div></template></el-table-column>
          <el-table-column label="上传文件" min-width="180" show-overflow-tooltip><template #default="scope">{{ scope.row.file_names.join('、') || '--' }}</template></el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="培训病例" name="training">
        <div class="training-toolbar"><span>共 {{ training_cases.length }} 个病例，发布状态会影响培训端病例库。</span><el-button type="primary" :icon="Refresh" :loading="training_loading" @click="loadTrainingCases">刷新病例</el-button></div>
        <el-table v-loading="training_loading" :data="training_cases" stripe class="data-table" empty-text="暂无培训病例">
          <el-table-column prop="title" label="病例名称" min-width="180" /><el-table-column prop="category" label="分类" width="120" /><el-table-column prop="difficulty" label="难度" width="90" /><el-table-column label="决策点" width="90"><template #default="scope">{{ scope.row.questions.length }} 个</template></el-table-column><el-table-column label="发布状态" width="120"><template #default="scope"><el-tag :type="publication_type[scope.row.publication_status]">{{ publication_text[scope.row.publication_status] }}</el-tag></template></el-table-column><el-table-column label="操作" width="110" fixed="right"><template #default="scope"><el-button link type="primary" @click="openEditor(scope.row)">编辑</el-button></template></el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <el-drawer v-model="editor_visible" title="编辑培训病例" size="78%" :close-on-click-modal="false">
      <template v-if="editing_case">
        <el-alert title="保存后会立即更新管理端数据；只有已发布病例会显示在培训端。" type="warning" :closable="false" show-icon />
        <el-form label-position="top" class="editor-form">
          <div class="form-grid">
            <el-form-item label="病例名称"><el-input v-model="editing_case.title" /></el-form-item>
            <el-form-item label="病例分类"><el-input v-model="editing_case.category" /></el-form-item>
            <el-form-item label="难度"><el-select v-model="editing_case.difficulty" style="width:100%"><el-option label="初级" value="初级" /><el-option label="中级" value="中级" /><el-option label="高级" value="高级" /></el-select></el-form-item>
            <el-form-item label="发布状态"><el-select v-model="editing_case.publication_status" style="width:100%"><el-option label="草稿" value="draft" /><el-option label="已发布" value="published" /><el-option label="已下线" value="offline" /></el-select></el-form-item>
            <el-form-item label="预计用时（分钟）"><el-input-number v-model="editing_case.estimated_minutes" :min="1" :max="180" /></el-form-item>
            <el-form-item label="训练重点（用逗号分隔）"><el-input v-model="focus_text" /></el-form-item>
          </div>
          <el-form-item label="患者资料"><el-input v-model="editing_case.patient_profile" type="textarea" :rows="3" /></el-form-item>
          <el-form-item label="初始评估"><el-input v-model="editing_case.initial_assessment" type="textarea" :rows="3" /></el-form-item>
          <section v-for="(question, question_index) in editing_case.questions" :key="question.id" class="question-editor">
            <div class="question-heading"><h3>决策点 {{ question_index + 1 }}</h3><el-tag size="small">{{ question.id }}</el-tag></div>
            <div class="form-grid"><el-form-item label="问题"><el-input v-model="question.prompt" /></el-form-item><el-form-item label="评分维度"><el-input v-model="question.dimension" /></el-form-item><el-form-item label="满分"><el-input-number v-model="question.max_score" :min="1" :max="1000" /></el-form-item><el-form-item label="推荐选项"><el-select v-model="question.recommended_option" style="width:100%"><el-option v-for="option in question.options" :key="option.id" :label="option.id" :value="option.id" /></el-select></el-form-item></div>
            <div v-for="option in question.options" :key="option.id" class="option-editor"><div class="option-title"><el-tag size="small" type="info">{{ option.id }}</el-tag><el-checkbox v-model="option.critical_error">严重错误</el-checkbox></div><el-input v-model="option.text" class="option-text" placeholder="选项内容" /><el-input-number v-model="option.score" :min="0" :max="question.max_score" /><el-input v-model="option.feedback" type="textarea" :rows="2" placeholder="选择后的解析" /></div>
          </section>
        </el-form>
      </template>
      <template #footer><el-button @click="editor_visible = false">取消</el-button><el-button type="primary" :loading="saving" @click="saveCase">保存病例</el-button></template>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, SwitchButton } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { ManagementService } from '@/services/management'
import type { ManagedTrainingCase, ManagementClinicalCase } from '@/types'

const router = useRouter(); const active_tab = ref('clinical'); const clinical_cases = ref<ManagementClinicalCase[]>([]); const training_cases = ref<ManagedTrainingCase[]>([]); const clinical_loading = ref(false); const training_loading = ref(false); const editor_visible = ref(false); const saving = ref(false); const editing_case = ref<ManagedTrainingCase>(); const focus_text = ref('')
const status_text: Record<string,string> = { uploaded:'待分析', processing:'分析中', completed:'已完成', failed:'失败' }; const status_type: Record<string,'warning'|'success'|'danger'|'info'> = { uploaded:'info', processing:'warning', completed:'success', failed:'danger' }; const publication_text: Record<string,string> = { draft:'草稿', published:'已发布', offline:'已下线' }; const publication_type: Record<string,'warning'|'success'|'info'> = { draft:'warning', published:'success', offline:'info' }
const loadClinicalCases = async () => { try { clinical_loading.value = true; clinical_cases.value = (await ManagementService.listClinicalCases()).cases } catch (error) { ElMessage.error(error instanceof Error ? error.message : '医生病例加载失败') } finally { clinical_loading.value = false } }
const loadTrainingCases = async () => { try { training_loading.value = true; training_cases.value = (await ManagementService.listTrainingCases()).cases } catch (error) { ElMessage.error(error instanceof Error ? error.message : '培训病例加载失败') } finally { training_loading.value = false } }
const openEditor = (item: ManagedTrainingCase) => { editing_case.value = JSON.parse(JSON.stringify(item)) as ManagedTrainingCase; focus_text.value = item.focus.join('、'); editor_visible.value = true }
const saveCase = async () => { if (!editing_case.value) return; editing_case.value.focus = focus_text.value.split(/[、,，]/).map(item => item.trim()).filter(Boolean); if (!editing_case.value.focus.length) { ElMessage.warning('至少填写一个训练重点'); return }; try { saving.value = true; const response = await ManagementService.updateTrainingCase(editing_case.value.id, editing_case.value); const index = training_cases.value.findIndex(item => item.id === response.case.id); if (index >= 0) training_cases.value[index] = response.case; editor_visible.value = false; ElMessage.success('培训病例已保存') } catch (error) { ElMessage.error(error instanceof Error ? error.message : '培训病例保存失败') } finally { saving.value = false } }
onMounted(() => { loadClinicalCases(); loadTrainingCases() })
</script>

<style scoped>
.management-view{max-width:1280px;margin:0 auto}.view-header,.title-row,.training-toolbar,.case-card-header,.question-heading,.option-title,.result-tags{display:flex;align-items:center}.view-header{justify-content:space-between;gap:18px;margin-bottom:18px}.title-row{gap:10px;flex-wrap:wrap}h2{margin:0;font-size:24px}.view-header p{margin:8px 0 0;color:#606266}.management-tabs{margin-top:18px}.refresh-button{margin:18px 0 12px}.data-table{width:100%}.secondary{display:block;margin-top:4px;color:#909399;font-size:12px}.result-tags{flex-wrap:wrap;gap:5px}.training-toolbar{justify-content:space-between;gap:12px;margin:18px 0 12px;color:#606266}.editor-form{margin-top:18px}.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 16px}.question-editor{padding:20px 0;border-top:1px solid #dcdfe6}.question-heading{gap:9px;margin-bottom:14px}.question-heading h3{margin:0;font-size:17px}.option-editor{display:grid;grid-template-columns:90px minmax(160px,1fr) 100px minmax(200px,1fr);gap:10px;align-items:start;padding:12px;margin-bottom:8px;border:1px solid #ebeef5;border-radius:5px}.option-title{justify-content:space-between;gap:6px}.option-text{min-width:0}.option-editor :deep(.el-input-number){width:100%}@media(max-width:850px){.form-grid,.option-editor{grid-template-columns:1fr}.view-header,.training-toolbar{align-items:flex-start;flex-direction:column}.option-title{justify-content:flex-start}}
</style>
