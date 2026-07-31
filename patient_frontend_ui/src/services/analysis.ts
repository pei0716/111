import { api_service } from './api'
import type {
  RiskPortrait,
  AnesthesiaPlanRecommendation,
  AnesthesiaPlanReviewRequest,
  AnesthesiaPlanReviewResponse,
  PlanRiskAnalysis,
  IndicatorConfirmationRequest,
  IndicatorConfirmationResponse,
  ConsentConversation,
  ConversationEditRequest,
  ConversationConfirmRequest,
  ConversationArchiveRequest,
  ConversationResponse,
  AnalysisStartResponse,
  AnalysisResultResponse
} from '@/types'

export class AnalysisService {
  private static readonly POLL_INTERVAL = 2000
  private static readonly POLL_TIMEOUT = 20 * 60 * 1000
  
  static async startAnalysisTask(file_ids: string[]): Promise<AnalysisStartResponse> {
    return api_service.post<AnalysisStartResponse>('/analysis/start', { file_ids })
  }
  
  static async getAnalysisResult(task_id: string): Promise<AnalysisResultResponse> {
    return api_service.get<AnalysisResultResponse>(`/analysis/result/${task_id}`)
  }
  
  static async getTaskStatus(task_id: string): Promise<{ status: string }> {
    return api_service.get<{ status: string }>(`/analysis/status/${task_id}`)
  }

  static async reviewAnesthesiaPlan(
    task_id: string,
    review: AnesthesiaPlanReviewRequest
  ): Promise<AnesthesiaPlanReviewResponse> {
    return api_service.post<AnesthesiaPlanReviewResponse>(`/analysis/plan/${task_id}/review`, review)
  }

  static async confirmPlanRiskIndicator(
    task_id: string,
    indicator_id: string,
    confirmation: IndicatorConfirmationRequest
  ): Promise<IndicatorConfirmationResponse> {
    return api_service.post<IndicatorConfirmationResponse>(
      `/analysis/plan-risk/${task_id}/indicators/${indicator_id}/confirm`,
      confirmation
    )
  }

  static async editConsentConversation(
    task_id: string,
    payload: ConversationEditRequest
  ): Promise<ConversationResponse> {
    return api_service.put<ConversationResponse>(`/analysis/consent/${task_id}`, payload)
  }

  static async confirmConsentConversation(
    task_id: string,
    payload: ConversationConfirmRequest
  ): Promise<ConversationResponse> {
    return api_service.post<ConversationResponse>(
      `/analysis/consent/${task_id}/confirm`,
      payload
    )
  }

  static async archiveConsentConversation(
    task_id: string,
    payload: ConversationArchiveRequest
  ): Promise<ConversationResponse> {
    return api_service.post<ConversationResponse>(
      `/analysis/consent/${task_id}/archive`,
      payload
    )
  }
  
  static async pollAnalysisResult(
    task_id: string,
    on_status_change?: (status: string) => void,
    on_complete?: (
      result: RiskPortrait,
      anesthesia_plan: AnesthesiaPlanRecommendation,
      plan_risk_analysis: PlanRiskAnalysis,
      consent_conversation: ConsentConversation
    ) => void,
    on_error?: (error: Error) => void
  ): Promise<RiskPortrait> {
    const start_time = Date.now()
    
    return new Promise((resolve, reject) => {
      const poll = async () => {
        try {
          if (Date.now() - start_time > this.POLL_TIMEOUT) {
            const error = new Error('分析任务超时，请稍后重试')
            on_error?.(error)
            reject(error)
            return
          }
          
          const { status } = await this.getTaskStatus(task_id)
          on_status_change?.(status)
          
          if (status === 'completed') {
            const response = await this.getAnalysisResult(task_id)
            if (!response.risk_portrait) {
              throw new Error('分析已完成，但未返回风险评估结果')
            }
            if (!response.anesthesia_plan) {
              throw new Error('分析已完成，但未返回麻醉方案辅助推荐')
            }
            if (!response.plan_risk_analysis) {
              throw new Error('分析已完成，但未返回麻醉方案风险审核结果')
            }
            if (!response.consent_conversation) {
              throw new Error('分析已完成，但未返回麻醉知情谈话辅助内容')
            }
            on_complete?.(
              response.risk_portrait,
              response.anesthesia_plan,
              response.plan_risk_analysis,
              response.consent_conversation
            )
            resolve(response.risk_portrait)
          } else if (status === 'failed') {
            const response = await this.getAnalysisResult(task_id)
            const error = new Error(response.error_message || '分析任务失败')
            on_error?.(error)
            reject(error)
          } else {
            setTimeout(poll, this.POLL_INTERVAL)
          }
        } catch (error) {
          on_error?.(error as Error)
          reject(error)
        }
      }
      
      poll()
    })
  }
}
