<template>
  <div class="upload-view">
    <div class="view-header">
      <h2 class="view-title">患者医疗文件上传</h2>
      <p class="view-description">
        请上传患者的医疗文件，系统将自动进行围术期风险分析。支持上传以下六类文件：
      </p>
    </div>
    
    <div class="upload-grid">
      <FileUploader
        v-for="(item, index) in file_types"
        :key="item.type"
        :file_type="item.type"
        :file_index="item.index"
      />
    </div>
    
    <div class="upload-footer">
      <div class="upload-stats">
        <el-icon><InfoFilled /></el-icon>
        <span>已上传 {{ uploaded_count }} / 6 个文件</span>
      </div>
      
      <div class="upload-actions">
        <el-button
          size="large"
          @click="handleViewDemo"
        >
          <el-icon><View /></el-icon>
          查看演示
        </el-button>
        
        <el-button
          type="primary"
          size="large"
          :disabled="!can_start_analysis"
          :loading="is_analyzing"
          @click="handleStartAnalysis"
        >
          <el-icon><CaretRight /></el-icon>
          {{ is_analyzing ? '分析中...' : '开始分析' }}
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { InfoFilled, CaretRight, View } from '@element-plus/icons-vue'
import FileUploader from '@/components/FileUploader.vue'
import { FileType, FILE_TYPE_INDEX, RiskLevel, type RiskPortrait } from '@/types'
import { useUploadStore } from '@/stores/upload'
import { useAnalysisStore } from '@/stores/analysis'
import { AnalysisService } from '@/services/analysis'
import { ValidationService } from '@/services/validation'

const router = useRouter()
const upload_store = useUploadStore()
const analysis_store = useAnalysisStore()

const file_types = [
  { type: FileType.LABORATORY_REPORT, index: FILE_TYPE_INDEX[FileType.LABORATORY_REPORT] },
  { type: FileType.IMAGING_REPORT, index: FILE_TYPE_INDEX[FileType.IMAGING_REPORT] },
  { type: FileType.ECG_REPORT, index: FILE_TYPE_INDEX[FileType.ECG_REPORT] },
  { type: FileType.ADMISSION_RECORD, index: FILE_TYPE_INDEX[FileType.ADMISSION_RECORD] },
  { type: FileType.SURGERY_APPLICATION, index: FILE_TYPE_INDEX[FileType.SURGERY_APPLICATION] },
  { type: FileType.PREVIOUS_ANESTHESIA, index: FILE_TYPE_INDEX[FileType.PREVIOUS_ANESTHESIA] }
]

const uploaded_count = computed(() => upload_store.uploadedFileCount)
const can_start_analysis = computed(() => upload_store.hasUploadedFiles && !upload_store.is_analyzing)
const is_analyzing = computed(() => upload_store.is_analyzing)

const handleViewDemo = () => {
  const demo_data: RiskPortrait = {
    schema_version: '1.0',
    patient_overview: {
      age: 65,
      sex: '男',
      weight_kg: 72,
      height_cm: 170,
      bmi: 24.9,
      asa_class: 'ASA III级',
      surgery_name: '腹腔镜胆囊切除术',
      underlying_diseases: ['高血压', '2型糖尿病'],
      allergy_history: ['青霉素过敏'],
      medication_history: ['阿司匹林', '二甲双胍']
    },
    overall_risk_level: RiskLevel.MEDIUM,
    data_completeness: {
      assessed_dimensions: 7,
      total_dimensions: 7,
      status: '完整'
    },
    summary: '患者为65岁男性，合并高血压和2型糖尿病，ASA III级，拟行腹腔镜胆囊切除术。综合评估为中等风险，需重点关注循环系统和代谢管理。',
    risk_dimensions: [
      {
        dimension: '气道',
        risk_level: RiskLevel.LOW,
        overview: '气道评估未见明显异常， Mallampati分级I级，甲颏距离正常。',
        findings: [
          {
            rule_id: 'AIRWAY_001',
            risk_level: RiskLevel.LOW,
            evidence: 'Mallampati分级I级，甲颏距离>6cm，颈部活动度正常',
            advice: '可按常规方案进行气道管理',
            basis_ids: ['KB_AIRWAY_001']
          }
        ]
      },
      {
        dimension: '循环',
        risk_level: RiskLevel.MEDIUM,
        overview: '患者有高血压病史，术前血压控制欠佳，围术期心血管事件风险增加。',
        findings: [
          {
            rule_id: 'CIRC_001',
            risk_level: RiskLevel.MEDIUM,
            evidence: '高血压病史10年，术前血压145/95mmHg',
            advice: '建议术前优化血压控制，术中加强血流动力学监测',
            basis_ids: ['KB_CIRC_001', 'KB_CIRC_002']
          }
        ]
      },
      {
        dimension: '呼吸',
        risk_level: RiskLevel.LOW,
        overview: '呼吸系统功能评估未见明显异常，无吸烟史，肺功能正常。',
        findings: [
          {
            rule_id: 'RESP_001',
            risk_level: RiskLevel.LOW,
            evidence: '无吸烟史，SpO2 98%，呼吸音清',
            advice: '常规呼吸管理即可',
            basis_ids: ['KB_RESP_001']
          }
        ]
      },
      {
        dimension: '凝血',
        risk_level: RiskLevel.MEDIUM,
        overview: '患者长期服用阿司匹林，围术期出血风险增加。',
        findings: [
          {
            rule_id: 'COAG_001',
            risk_level: RiskLevel.MEDIUM,
            evidence: '长期服用阿司匹林100mg qd，血小板计数正常',
            advice: '建议术前7天停用阿司匹林，评估血栓与出血风险平衡',
            basis_ids: ['KB_COAG_001']
          }
        ]
      },
      {
        dimension: '代谢',
        risk_level: RiskLevel.MEDIUM,
        overview: '2型糖尿病病史，血糖控制一般，围术期代谢紊乱风险增加。',
        findings: [
          {
            rule_id: 'META_001',
            risk_level: RiskLevel.MEDIUM,
            evidence: '2型糖尿病5年，HbA1c 7.2%，空腹血糖8.2mmol/L',
            advice: '术前优化血糖控制，术中加强血糖监测，避免低血糖',
            basis_ids: ['KB_META_001', 'KB_META_002']
          }
        ]
      },
      {
        dimension: '肝肾功能',
        risk_level: RiskLevel.LOW,
        overview: '肝肾功能未见明显异常，可耐受常规麻醉药物。',
        findings: [
          {
            rule_id: 'HEPARENAL_001',
            risk_level: RiskLevel.LOW,
            evidence: 'ALT 25U/L, Cr 78μmol/L, BUN 6.5mmol/L',
            advice: '常规药物选择即可',
            basis_ids: ['KB_HEPARENAL_001']
          }
        ]
      },
      {
        dimension: '术后恢复',
        risk_level: RiskLevel.MEDIUM,
        overview: '合并多种基础疾病，术后恢复期需加强监护。',
        findings: [
          {
            rule_id: 'RECOVERY_001',
            risk_level: RiskLevel.MEDIUM,
            evidence: '高龄、高血压、糖尿病等多重风险因素',
            advice: '建议术后入PACU延长观察，加强多学科协作',
            basis_ids: ['KB_RECOVERY_001']
          }
        ]
      }
    ],
    knowledge_sources: [
      { id: 'KB_AIRWAY_001', title: '气道评估指南', source: '中华医学会麻醉学分会', version: '2020版' },
      { id: 'KB_CIRC_001', title: '围术期高血压管理专家共识', source: '中华医学会麻醉学分会', version: '2019版' },
      { id: 'KB_CIRC_002', title: '心血管风险评估指南', source: '美国心脏病学会', version: '2014版' },
      { id: 'KB_RESP_001', title: '围术期呼吸管理指南', source: '中华医学会麻醉学分会', version: '2020版' },
      { id: 'KB_COAG_001', title: '抗凝药物围术期管理指南', source: '中华医学会麻醉学分会', version: '2021版' },
      { id: 'KB_META_001', title: '围术期血糖管理专家共识', source: '中华医学会麻醉学分会', version: '2020版' },
      { id: 'KB_META_002', title: '糖尿病围术期管理指南', source: '美国糖尿病协会', version: '2021版' },
      { id: 'KB_HEPARENAL_001', title: '肝肾功能与麻醉用药', source: '中华医学会麻醉学分会', version: '2019版' },
      { id: 'KB_RECOVERY_001', title: '术后恢复期管理指南', source: '中华医学会麻醉学分会', version: '2020版' }
    ],
    disclaimer: '本分析结果仅供参考，不构成医疗建议。最终诊断和治疗方案请以临床医生判断为准。',
    trace: {
      mode: 'rule-based',
      matched_rule_ids: ['AIRWAY_001', 'CIRC_001', 'RESP_001', 'COAG_001', 'META_001', 'HEPARENAL_001', 'RECOVERY_001'],
      generated_at: new Date().toISOString()
    }
  }
  
  analysis_store.setAnalysisResult(demo_data)
    router.push('/doctor/result')
}

const handleStartAnalysis = async () => {
  const is_valid = await ValidationService.validateBeforeAnalysis()
  if (!is_valid) {
    return
  }
  
  try {
    upload_store.setAnalyzing(true)
    analysis_store.startAnalysis()
    
    const file_ids = upload_store.getUploadedFileIds()
    const response = await AnalysisService.startAnalysisTask(file_ids)
    
    analysis_store.setTaskId(response.task_id)
    
    ElMessage.success('分析任务已启动，正在处理中...')
    
    const result = await AnalysisService.pollAnalysisResult(
      response.task_id,
      (status) => {
        analysis_store.updateStatus(status as any)
      },
      (result, anesthesia_plan, plan_risk_analysis, consent_conversation) => {
        analysis_store.setAnalysisResult(result)
        analysis_store.setAnesthesiaPlan(anesthesia_plan)
        analysis_store.setPlanRiskAnalysis(plan_risk_analysis)
        analysis_store.setConsentConversation(consent_conversation)
        upload_store.setAnalyzing(false)
        ElMessage.success('分析完成，正在跳转到结果页面...')
        router.push('/doctor/result')
      },
      (error) => {
        analysis_store.setErrorMessage(error.message)
        upload_store.setAnalyzing(false)
        ElMessage.error(error.message)
      }
    )
  } catch (error: any) {
    upload_store.setAnalyzing(false)
    analysis_store.setErrorMessage(error.message)
    ElMessage.error(error.message || '分析任务启动失败')
  }
}
</script>

<style scoped>
.upload-view {
  max-width: 1200px;
  margin: 0 auto;
}

.view-header {
  margin-bottom: 24px;
}

.view-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.view-description {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
}

.upload-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.upload-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.upload-stats {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #606266;
}

.upload-actions {
  display: flex;
  gap: 12px;
}
</style>
