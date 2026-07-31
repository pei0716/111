import { defineStore } from 'pinia'
import { AnalysisStatus } from '@/types'
import type {
  AnalysisState,
  RiskPortrait,
  AnesthesiaPlanRecommendation,
  PlanRiskAnalysis,
  ConsentConversation
} from '@/types'

export const useAnalysisStore = defineStore('analysis', {
  state: (): AnalysisState => ({
    task_id: '',
    status: AnalysisStatus.IDLE,
    risk_portrait: undefined,
    anesthesia_plan: undefined,
    plan_risk_analysis: undefined,
    consent_conversation: undefined,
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
      this.anesthesia_plan = undefined
      this.plan_risk_analysis = undefined
      this.consent_conversation = undefined
      this.status = AnalysisStatus.COMPLETED
      this.completed_at = new Date().toISOString()
    },

    setAnesthesiaPlan(anesthesia_plan: AnesthesiaPlanRecommendation) {
      this.anesthesia_plan = anesthesia_plan
    },

    setPlanRiskAnalysis(plan_risk_analysis: PlanRiskAnalysis) {
      this.plan_risk_analysis = plan_risk_analysis
    },

    setConsentConversation(consent_conversation: ConsentConversation) {
      this.consent_conversation = consent_conversation
    },
    
    setErrorMessage(error_message: string) {
      this.error_message = error_message
      this.status = AnalysisStatus.FAILED
    },
    
    startAnalysis() {
      this.status = AnalysisStatus.PROCESSING
      this.created_at = new Date().toISOString()
      this.error_message = undefined
      this.anesthesia_plan = undefined
      this.plan_risk_analysis = undefined
      this.consent_conversation = undefined
    },
    
    clearAnalysisState() {
      this.task_id = ''
      this.status = AnalysisStatus.IDLE
      this.risk_portrait = undefined
      this.anesthesia_plan = undefined
      this.plan_risk_analysis = undefined
      this.consent_conversation = undefined
      this.error_message = undefined
      this.created_at = undefined
      this.completed_at = undefined
    }

  }
})
