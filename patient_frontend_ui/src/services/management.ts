import { api_service } from './api'
import type { ManagedTrainingCase, ManagementClinicalCase, KnowledgeDocument, KnowledgeDocumentPayload } from '@/types'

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

  static async listKnowledge(): Promise<{
    documents: KnowledgeDocument[]
    dimensions: string[]
    referenced_document_count: number
  }> {
    return api_service.get('/management/knowledge')
  }

  static async createKnowledge(
    document: KnowledgeDocument & KnowledgeDocumentPayload
  ): Promise<{ document: KnowledgeDocument }> {
    return api_service.post('/management/knowledge', document)
  }

  static async updateKnowledge(
    id: string,
    document: KnowledgeDocumentPayload
  ): Promise<{ document: KnowledgeDocument }> {
    return api_service.put(`/management/knowledge/${encodeURIComponent(id)}`, document)
  }

  static async deleteKnowledge(id: string): Promise<void> {
    await api_service.delete(`/management/knowledge/${encodeURIComponent(id)}`)
  }
}
