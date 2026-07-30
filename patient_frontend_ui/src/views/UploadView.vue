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
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { InfoFilled, CaretRight } from '@element-plus/icons-vue'
import FileUploader from '@/components/FileUploader.vue'
import { FileType, FILE_TYPE_INDEX } from '@/types'
import { useUploadStore } from '@/stores/upload'
import { useAnalysisStore } from '@/stores/analysis'
import { AnalysisService } from '@/services/analysis'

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

const handleStartAnalysis = async () => {
  if (!upload_store.hasUploadedFiles) {
    ElMessage.warning('请至少上传1个文件')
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
      (result) => {
        analysis_store.setAnalysisResult(result)
        upload_store.setAnalyzing(false)
        ElMessage.success('分析完成，正在跳转到结果页面...')
        router.push('/result')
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
</style>