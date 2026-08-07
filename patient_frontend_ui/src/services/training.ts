import { api_service } from './api'
import type { TrainingCase, TrainingCaseSummary, TrainingReport } from '@/types'

export class TrainingService {
  static async listCases(): Promise<{ cases: TrainingCaseSummary[] }> {
    return api_service.get<{ cases: TrainingCaseSummary[] }>('/training/cases')
  }

  static async getCase(case_id: string): Promise<{ case: TrainingCase }> {
    return api_service.get<{ case: TrainingCase }>(`/training/cases/${case_id}`)
  }

  static async evaluate(
    case_id: string,
    answers: Record<string, string>,
    elapsed_seconds: number
  ): Promise<{ report: TrainingReport }> {
    return api_service.post<{ report: TrainingReport }>('/training/attempts/evaluate', {
      case_id,
      answers,
      elapsed_seconds
    })
  }

  static async getReport(attempt_id: string): Promise<{ report: TrainingReport }> {
    return api_service.get<{ report: TrainingReport }>(`/training/attempts/${attempt_id}`)
  }
}
