<template>
  <div class="file-uploader">
    <div class="uploader-header">
      <span class="file-index">{{ file_index }}</span>
      <span class="file-type-name">{{ file_type }}</span>
    </div>
    
    <div class="uploader-content">
      <div v-if="!upload_state || upload_state.upload_status === 'idle'" class="upload-area">
        <el-upload
          ref="upload_ref"
          :auto-upload="false"
          :show-file-list="false"
          :accept="'.pdf'"
          :on-change="handleFileChange"
          drag
        >
          <el-icon class="upload-icon"><UploadFilled /></el-icon>
          <div class="upload-text">
            <span>点击或拖拽文件到此区域上传</span>
            <span class="upload-hint">仅支持PDF格式，最大50MB</span>
          </div>
        </el-upload>
      </div>
      
      <div v-else-if="upload_state.upload_status === 'uploading'" class="uploading-area">
        <el-icon class="file-icon"><Document /></el-icon>
        <div class="upload-info">
          <span class="file-name">{{ upload_state.file_name }}</span>
          <el-progress 
            :percentage="upload_state.upload_progress" 
            :stroke-width="8"
            :show-text="true"
          />
        </div>
      </div>
      
      <div v-else-if="upload_state.upload_status === 'success'" class="success-area">
        <el-icon class="success-icon"><CircleCheckFilled /></el-icon>
        <div class="upload-info">
          <span class="file-name">{{ upload_state.file_name }}</span>
          <span class="file-size">{{ formatFileSize(upload_state.file_size) }}</span>
        </div>
        <div class="upload-actions">
          <el-button type="danger" size="small" @click="handleDelete">
            <el-icon><Delete /></el-icon>
            删除
          </el-button>
        </div>
      </div>
      
      <div v-else-if="upload_state.upload_status === 'error'" class="error-area">
        <el-icon class="error-icon"><CircleCloseFilled /></el-icon>
        <div class="upload-info">
          <span class="error-text">{{ upload_state.error_message || '上传失败' }}</span>
        </div>
        <div class="upload-actions">
          <el-button type="primary" size="small" @click="handleRetry">
            <el-icon><RefreshRight /></el-icon>
            重试
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { UploadFilled, Document, CircleCheckFilled, CircleCloseFilled, Delete, RefreshRight } from '@element-plus/icons-vue'
import { FileType, UploadStatus } from '@/types'
import { useUploadStore } from '@/stores/upload'
import { FileService } from '@/services/file'

const props = defineProps<{
  file_type: FileType
  file_index: string
}>()

const upload_store = useUploadStore()

const selected_file = ref<File | null>(null)

const upload_state = computed(() => upload_store.getUploadState(props.file_type))

const handleFileChange = async (upload_file: any) => {
  const file = upload_file.raw as File
  selected_file.value = file
  
  try {
    await ElMessageBox.confirm(
      `确定上传文件 "${file.name}" 吗？上传后将自动重命名为 "${props.file_index}_${props.file_type}.pdf"`,
      '确认上传',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    await uploadFile(file)
  } catch {
    ElMessage.info('已取消上传')
  }
}

const uploadFile = async (file: File) => {
  upload_store.updateUploadState(props.file_type, {
    file_type: props.file_type,
    file_name: file.name,
    file_size: file.size,
    upload_progress: 0,
    upload_status: UploadStatus.UPLOADING
  })
  
  try {
    const response = await FileService.uploadFile(
      file,
      props.file_type,
      (progress) => {
        upload_store.updateUploadState(props.file_type, {
          upload_progress: progress
        })
      }
    )
    
    upload_store.updateUploadState(props.file_type, {
      upload_status: UploadStatus.SUCCESS,
      upload_progress: 100,
      file_id: response.file_id,
      upload_time: new Date().toISOString()
    })
    
    ElMessage.success(`${props.file_type}上传成功`)
  } catch (error: any) {
    upload_store.updateUploadState(props.file_type, {
      upload_status: UploadStatus.ERROR,
      error_message: error.message || '上传失败'
    })
    
    ElMessage.error(error.message || '上传失败')
  }
}

const handleDelete = async () => {
  try {
    await ElMessageBox.confirm(
      '确定删除该文件吗？',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    upload_store.clearUploadState(props.file_type)
    ElMessage.success('文件已删除')
  } catch {
    ElMessage.info('已取消删除')
  }
}

const handleRetry = () => {
  if (selected_file.value) {
    uploadFile(selected_file.value)
  }
}

const formatFileSize = (size: number): string => {
  if (size < 1024) {
    return `${size} B`
  } else if (size < 1024 * 1024) {
    return `${(size / 1024).toFixed(2)} KB`
  } else {
    return `${(size / 1024 / 1024).toFixed(2)} MB`
  }
}
</script>

<style scoped>
.file-uploader {
  background: white;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.uploader-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.file-index {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 4px;
  font-weight: 600;
  font-size: 14px;
}

.file-type-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.uploader-content {
  min-height: 120px;
}

.upload-area {
  width: 100%;
}

.upload-icon {
  font-size: 48px;
  color: #dcdfe6;
  margin-bottom: 8px;
}

.upload-text {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.upload-hint {
  font-size: 12px;
  color: #909399;
}

.uploading-area,
.success-area,
.error-area {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 4px;
}

.file-icon {
  font-size: 32px;
  color: #409eff;
}

.success-icon {
  font-size: 32px;
  color: #67c23a;
}

.error-icon {
  font-size: 32px;
  color: #f56c6c;
}

.upload-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.file-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.file-size {
  font-size: 12px;
  color: #909399;
}

.error-text {
  font-size: 14px;
  color: #f56c6c;
}

.upload-actions {
  display: flex;
  gap: 8px;
}
</style>