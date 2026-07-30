import { defineStore } from 'pinia'
import { AnalysisStatus } from '@/types'
import type { AnalysisState, RiskPortrait } from '@/types'

export const useAnalysisStore = defineStore('analysis', {
  state: (): AnalysisState => ({
    task_id: '',
    status: AnalysisStatus.IDLE,
    risk_portrait: undefined,
    error_message: undefined,
    created_at: undefined,
    completed_at: undefined
  }),
  
  getters: {
    isProcessing: (state) => state.status === AnalysisStatus.PROCESSING,
    isCompleted: (state) => state.status === AnalysisStatus.COMPLETED,
    isFailed: (state) => state.status === AnalysisStatus.FAILED,
    hasResult: (state) => !!state.risk_portrait
  },
  
  actions: {
    setTaskId(task_id: string) {
      this.task_id = task_id
    },
    
    updateStatus(status: AnalysisStatus) {
      this.status = status
    },
    
    setAnalysisResult(risk_portrait: RiskPortrait) {
      this.risk_portrait = risk_portrait
      this.status = AnalysisStatus.COMPLETED
      this.completed_at = new Date().toISOString()
    },
    
    setErrorMessage(error_message: string) {
      this.error_message = error_message
      this.status = AnalysisStatus.FAILED
    },
    
    startAnalysis() {
      this.status = AnalysisStatus.PROCESSING
      this.created_at = new Date().toISOString()
      this.error_message = undefined
    },
    
    clearAnalysisState() {
      this.task_id = ''
      this.status = AnalysisStatus.IDLE
      this.risk_portrait = undefined
      this.error_message = undefined
      this.created_at = undefined
      this.completed_at = undefined
    }

  }
})