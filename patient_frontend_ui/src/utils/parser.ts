import { RiskLevel } from '@/types'
import type { RiskPortrait } from '@/types'

export class DataParser {
  static parseRiskPortrait(json: any): { data?: RiskPortrait; error?: string; missing_fields?: string[] } {
    const missing_fields: string[] = []
    
    if (!json.schema_version) {
      missing_fields.push('schema_version')
    }
    
    if (!json.patient_overview) {
      missing_fields.push('patient_overview')
    }
    
    if (!json.overall_risk_level) {
      missing_fields.push('overall_risk_level')
    }
    
    if (!json.risk_dimensions || !Array.isArray(json.risk_dimensions)) {
      missing_fields.push('risk_dimensions')
    }
    
    if (missing_fields.length > 0) {
      return { 
        error: '数据完整性校验失败，缺少必要字段', 
        missing_fields 
      }
    }
    
    if (json.schema_version !== '1.0') {
      console.warn(`Schema版本不匹配: 期望1.0, 实际${json.schema_version}`)
    }
    
    try {
      const risk_portrait: RiskPortrait = {
        schema_version: json.schema_version,
        patient_overview: json.patient_overview,
        overall_risk_level: json.overall_risk_level as RiskLevel,
        data_completeness: json.data_completeness || {
          assessed_dimensions: 0,
          total_dimensions: 7,
          status: '未知'
        },
        summary: json.summary || '',
        risk_dimensions: json.risk_dimensions,
        knowledge_sources: json.knowledge_sources || [],
        disclaimer: json.disclaimer || '本分析结果仅供参考，不构成医疗建议。最终诊断和治疗方案请以临床医生判断为准。',
        trace: json.trace || {
          mode: 'unknown',
          matched_rule_ids: [],
          generated_at: new Date().toISOString()
        }
      }
      
      return { data: risk_portrait }
    } catch (error) {
      return { error: `数据解析失败: ${error}` }
    }
  }
  
  static validateRiskLevel(level: string): RiskLevel {
    const valid_levels = [RiskLevel.LOW, RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.INSUFFICIENT]
    return valid_levels.includes(level as RiskLevel) ? level as RiskLevel : RiskLevel.INSUFFICIENT
  }
}