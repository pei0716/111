import { api_service } from './api'
import { FileType } from '@/types'
import type { UploadResponse } from '@/types'
import { FileValidator, FileNamer } from '@/utils/file'

export class FileService {
  static async uploadFile(
    file: File,
    file_type: FileType,
    on_progress?: (progress: number) => void
  ): Promise<UploadResponse> {
    const validation = FileValidator.validate(file)
    if (!validation.valid) {
      throw new Error(validation.error)
    }
    
    const formatted_file_name = FileNamer.generateFileName(file_type)
    
    const form_data = new FormData()
    form_data.append('file', file, formatted_file_name)
    form_data.append('file_type', file_type)
    
    const response = await api_service.post<UploadResponse>('/files/upload', form_data, {
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      onUploadProgress: (progress_event) => {
        if (on_progress && progress_event.total) {
          const progress = Math.round((progress_event.loaded * 100) / progress_event.total)
          on_progress(progress)
        }
      }
    })
    
    return response
  }
  
  static async getFilesList(): Promise<UploadResponse[]> {
    return api_service.get<UploadResponse[]>('/files/list')
  }
  
  static async deleteFile(file_id: string): Promise<void> {
    return api_service.delete(`/files/${file_id}`)
  }
}