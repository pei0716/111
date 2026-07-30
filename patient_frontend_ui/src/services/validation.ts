import { ElMessageBox } from 'element-plus'
import { useUploadStore } from '@/stores/upload'
import { UploadStatus } from '@/types'

export class ValidationService {
  static async validateBeforeAnalysis(): Promise<boolean> {
    const upload_store = useUploadStore()
    
    const uploaded_count = Array.from(upload_store.upload_states.values()).filter(
      (state) => state.upload_status === UploadStatus.SUCCESS
    ).length
    
    if (uploaded_count < 1) {
      await this.showValidationDialog()
      this.logValidationFailure(uploaded_count)
      return false
    }
    
    return true
  }
  
  static async showValidationDialog(): Promise<void> {
    await ElMessageBox.alert(
      '请至少上传一个文件后再进行分析',
      '提示',
      {
        confirmButtonText: '确定',
        type: 'warning',
        center: true
      }
    )
  }
  
  static logValidationFailure(uploaded_count: number): void {
    console.warn(`[前置校验失败] 已上传文件数量: ${uploaded_count}, 要求: 至少1个`)
  }
}