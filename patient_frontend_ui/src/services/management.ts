import { api_service } from './api'
import type { ManagedTrainingCase, ManagementClinicalCase } from '@/types'

export class ManagementService {
  static async listClinicalCases(): Promise<{ cases: ManagementClinicalCase[] }> {
    return api_service.get<{ cases: ManagementClinicalCase[] }>('/management/clinical-cases')
  }

  static async listTrainingCases(): Promise<{ cases: ManagedTrainingCase[] }> {
    return api_service.get<{ cases: ManagedTrainingCase[] }>('/management/training-cases')
  }

  static async updateTrainingCase(
    case_id: string,
    case_data: ManagedTrainingCase
  ): Promise<{ case: ManagedTrainingCase }> {
    return api_service.put<{ case: ManagedTrainingCase }>(
      `/management/training-cases/${case_id}`,
      case_data
    )
  }
}
