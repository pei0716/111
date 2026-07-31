import type { AnesthesiaPlanRecommendation, RiskPortrait } from '@/types'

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
