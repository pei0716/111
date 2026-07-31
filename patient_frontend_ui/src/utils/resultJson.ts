import type {
  AnesthesiaPlanRecommendation,
  ConsentConversation,
  PlanRiskAnalysis,
  RiskPortrait
} from '@/types'

const MAX_JSON_SIZE = 10 * 1024 * 1024
const PLAN_SECTION_KEYS = [
  'anesthesia_method',
  'monitoring',
  'preoperative_preparation',
  'medication_considerations',
  'postoperative_analgesia'
]

const isRecord = (value: unknown): value is Record<string, unknown> => {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

export const readLocalJson = async (file: File): Promise<unknown> => {
  if (!file.name.toLowerCase().endsWith('.json')) {
    throw new Error('请选择 JSON 文件')
  }
  if (file.size > MAX_JSON_SIZE) {
    throw new Error('JSON 文件不能超过 10MB')
  }

  try {
    return JSON.parse(await file.text())
  } catch {
    throw new Error('JSON 文件格式无效')
  }
}

export const isRiskPortrait = (value: unknown): value is RiskPortrait => {
  if (!isRecord(value)) return false
  return (
    isRecord(value.patient_overview) &&
    typeof value.overall_risk_level === 'string' &&
    isRecord(value.data_completeness) &&
    typeof value.summary === 'string' &&
    Array.isArray(value.risk_dimensions) &&
    typeof value.disclaimer === 'string'
  )
}

export const isAnesthesiaPlanRecommendation = (
  value: unknown
): value is AnesthesiaPlanRecommendation => {
  if (!isRecord(value) || !isRecord(value.sections) || !isRecord(value.review)) {
    return false
  }
  const sections = value.sections
  return (
    value.positioning === '辅助推荐' &&
    typeof value.summary === 'string' &&
    isRecord(value.patient_context) &&
    Array.isArray(value.review_focus) &&
    typeof value.disclaimer === 'string' &&
    PLAN_SECTION_KEYS.every((key) => {
      const section = sections[key]
      return isRecord(section) && typeof section.label === 'string' && Array.isArray(section.items)
    })
  )
}

export const isPlanRiskAnalysis = (value: unknown): value is PlanRiskAnalysis => {
  if (
    !isRecord(value) ||
    value.positioning !== '风险审核辅助' ||
    !isRecord(value.screening_basis) ||
    !isRecord(value.statistics) ||
    !Array.isArray(value.indicators)
  ) {
    return false
  }

  const basis = value.screening_basis
  return (
    typeof value.summary === 'string' &&
    typeof value.disclaimer === 'string' &&
    Array.isArray(basis.anesthesia_methods) &&
    Array.isArray(basis.patient_factors) &&
    Array.isArray(basis.surgery_factors) &&
    value.indicators.length > 0 &&
    value.indicators.every((item) => (
      isRecord(item) &&
      typeof item.id === 'string' &&
      typeof item.indicator === 'string' &&
      typeof item.anesthesia_risk === 'string' &&
      typeof item.recommendation === 'string' &&
      isRecord(item.doctor_confirmation)
    ))
  )
}

export const isConsentConversation = (value: unknown): value is ConsentConversation => {
  if (
    !isRecord(value) ||
    value.positioning !== '知情谈话辅助' ||
    !isRecord(value.patient_context) ||
    !isRecord(value.workflow) ||
    !Array.isArray(value.conversation_sections)
  ) {
    return false
  }
  return (
    typeof value.summary === 'string' &&
    typeof value.opening_statement === 'string' &&
    typeof value.disclaimer === 'string' &&
    Array.isArray(value.closing_checklist) &&
    ['draft', 'confirmed', 'archived'].includes(String(value.workflow.status)) &&
    value.conversation_sections.length > 0 &&
    value.conversation_sections.every((section) => (
      isRecord(section) &&
      typeof section.key === 'string' &&
      typeof section.label === 'string' &&
      Array.isArray(section.items) &&
      section.items.length > 0 &&
      section.items.every((item) => (
        isRecord(item) &&
        typeof item.id === 'string' &&
        typeof item.topic === 'string' &&
        typeof item.professional_version === 'string' &&
        typeof item.plain_language_version === 'string' &&
        Array.isArray(item.discussion_points) &&
        Array.isArray(item.source_refs)
      ))
    ))
  )
}
