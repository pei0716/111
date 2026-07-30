import { defineStore } from 'pinia'
import { FileType, UploadStatus } from '@/types'
import type { UploadState } from '@/types'

export const useUploadStore = defineStore('upload', {
  state: () => ({
    upload_states: new Map<FileType, UploadState>(),
    is_analyzing: false
  }),
  
  getters: {
    getUploadState: (state) => (file_type: FileType) => {
      return state.upload_states.get(file_type)
    },
    
    hasUploadedFiles: (state) => {
      return Array.from(state.upload_states.values()).some(
        (upload_state) => upload_state.upload_status === UploadStatus.SUCCESS
      )
    },
    
    uploadedFileCount: (state) => {
      return Array.from(state.upload_states.values()).filter(
        (upload_state) => upload_state.upload_status === UploadStatus.SUCCESS
      ).length
    },
    
    allUploadsComplete: (state) => {
      const states = Array.from(state.upload_states.values())
      if (states.length === 0) return false
      return states.every(
        (upload_state) => 
          upload_state.upload_status === UploadStatus.SUCCESS || 
          upload_state.upload_status === UploadStatus.IDLE
      )
    }
  },
  
  actions: {
    updateUploadState(file_type: FileType, state: Partial<UploadState>) {
      const current_state = this.upload_states.get(file_type) || {
        file_type,
        file_name: '',
        file_size: 0,
        upload_progress: 0,
        upload_status: UploadStatus.IDLE
      }
      
      this.upload_states.set(file_type, {
        ...current_state,
        ...state
      })
    },
    
    clearUploadState(file_type: FileType) {
      this.upload_states.delete(file_type)
    },
    
    clearAllUploadStates() {
      this.upload_states.clear()
    },
    
    setAnalyzing(is_analyzing: boolean) {
      this.is_analyzing = is_analyzing
    },
    
    getUploadedFileIds(): string[] {
      const file_ids: string[] = []
      this.upload_states.forEach((state) => {
        if (state.upload_status === UploadStatus.SUCCESS && state.file_id) {
          file_ids.push(state.file_id)
        }
      })
      return file_ids
    }

  }
})