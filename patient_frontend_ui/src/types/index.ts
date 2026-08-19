export enum FileType {
  LABORATORY_REPORT = '检验单',
  IMAGING_REPORT = '影像报告',
  ECG_REPORT = '心电图报告',
  ADMISSION_RECORD = '入院记录',
  SURGERY_APPLICATION = '手术申请单',
  PREVIOUS_ANESTHESIA = '既往麻醉记录'
}

export const FILE_TYPE_MAPPING: Record<FileType, string> = {
  [FileType.LABORATORY_REPORT]: '01_检验单.pdf',
  [FileType.IMAGING_REPORT]: '02_影像报告.pdf',
  [FileType.ECG_REPORT]: '03_心电图报告.pdf',
  [FileType.ADMISSION_RECORD]: '04_入院记录.pdf',
  [FileType.SURGERY_APPLICATION]: '05_手术申请单.pdf',
  [FileType.PREVIOUS_ANESTHESIA]: '06_既往麻醉记录.pdf'
}

export const FILE_TYPE_INDEX: Record<FileType, string> = {
  [FileType.LABORATORY_REPORT]: '01',
  [FileType.IMAGING_REPORT]: '02',
  [FileType.ECG_REPORT]: '03',
  [FileType.ADMISSION_RECORD]: '04',
  [FileType.SURGERY_APPLICATION]: '05',
  [FileType.PREVIOUS_ANESTHESIA]: '06'
}

export enum UploadStatus {
  IDLE = 'idle',
  UPLOADING = 'uploading',
  SUCCESS = 'success',
  ERROR = 'error'
}

export interface UploadState {
  file_type: FileType
  file_name: string
  file_size: number
  upload_progress: number
  upload_status: UploadStatus
  error_message?: string
  upload_time?: string
  file_id?: string
}

export enum AnalysisStatus {
  IDLE = 'idle',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed'
}

export interface AnalysisState {
  task_id: string
  status: AnalysisStatus
  risk_portrait?: RiskPortrait
  anesthesia_plan?: AnesthesiaPlanRecommendation
  plan_risk_analysis?: PlanRiskAnalysis
  consent_conversation?: ConsentConversation
  error_message?: string
  created_at?: string
  completed_at?: string
}

export enum RiskLevel {
  LOW = '低',
  MEDIUM = '中',
  HIGH = '高',
  INSUFFICIENT = '信息不足'
}

export interface PatientOverview {
  age: number
  sex: string
  weight_kg: number
  height_cm: number
  bmi: number
  asa_class: string
  surgery_name: string
  underlying_diseases?: string[]
  allergy_history?: string[]
  medication_history?: string[]
}

export interface DataCompleteness {
  assessed_dimensions: number
  total_dimensions: number
  status: string
}

export interface RiskFinding {
  rule_id: string
  risk_level: RiskLevel
  evidence: string
  advice: string
  basis_ids: string[]
}

export interface RiskDimension {
  dimension: string
  risk_level: RiskLevel
  overview: string
  findings: RiskFinding[]
}

export interface KnowledgeSource {
  id: string
  title: string
  source: string
  version: string
}

export interface TraceInfo {
  mode: string
  llm_error?: string
  matched_rule_ids: string[]
  generated_at: string
}

export interface RiskPortrait {
  schema_version: string
  patient_overview: PatientOverview
  overall_risk_level: RiskLevel
  data_completeness: DataCompleteness
  summary: string
  risk_dimensions: RiskDimension[]
  knowledge_sources: KnowledgeSource[]
  disclaimer: string
  trace: TraceInfo
}

export type RecommendationPriority = '高' | '中' | '低'
export type ReviewStatus = 'pending' | 'approved' | 'revision_required'
export type ReviewDecision = 'approved' | 'revision_required'

export interface AnesthesiaPlanItem {
  title: string
  recommendation: string
  rationale: string
  cautions: string[]
  related_risks: string[]
  priority: RecommendationPriority
}

export interface AnesthesiaPlanSection {
  label: string
  items: AnesthesiaPlanItem[]
}

export interface AnesthesiaPlanReview {
  status: ReviewStatus
  decision?: ReviewDecision | null
  reviewer_name?: string | null
  reviewer_id?: string | null
  comments?: string | null
  reviewed_at?: string | null
}

export interface AnesthesiaPlanRecommendation {
  schema_version: string
  module: string
  positioning: '辅助推荐'
  summary: string
  patient_context: {
    surgery_name?: string | null
    asa_class?: string | null
    overall_risk_level?: RiskLevel | null
    data_completeness?: DataCompleteness | null
    missing_information: string[]
  }
  review_focus: string[]
  sections: Record<string, AnesthesiaPlanSection>
  review: AnesthesiaPlanReview
  disclaimer: string
  trace: {
    mode: string
    generated_at: string
  }
}

export type IndicatorPriority = '高' | '中' | '低'
export type IndicatorAbnormality = '异常' | '需关注' | '信息缺失' | '方案冲突'
export type IndicatorConfirmationStatus =
  | 'pending'
  | 'confirmed'
  | 'adjustment_required'
  | 'not_applicable'
export type IndicatorConfirmationDecision = Exclude<IndicatorConfirmationStatus, 'pending'>

export interface DoctorConfirmation {
  status: IndicatorConfirmationStatus
  decision?: IndicatorConfirmationDecision | null
  reviewer_name?: string | null
  reviewer_id?: string | null
  comments?: string | null
  confirmed_at?: string | null
}

export interface PlanRiskIndicator {
  id: string
  category: string
  indicator: string
  observed_value: string
  abnormality: IndicatorAbnormality
  anesthesia_risk: string
  recommendation: string
  priority: IndicatorPriority
  source_refs: string[]
  confirmation_question: string
  doctor_confirmation: DoctorConfirmation
}

export interface PlanRiskAnalysis {
  schema_version: string
  module: string
  positioning: '风险审核辅助'
  summary: string
  screening_basis: {
    anesthesia_methods: string[]
    patient_factors: string[]
    surgery_factors: string[]
  }
  indicators: PlanRiskIndicator[]
  statistics: {
    total: number
    high_priority: number
    pending: number
    confirmed: number
    adjustment_required: number
    not_applicable: number
  }
  disclaimer: string
  trace: {
    mode: string
    source_risk_generated_at?: string | null
    source_plan_generated_at?: string | null
    generated_at: string
  }
}

export type ConversationWorkflowStatus = 'draft' | 'confirmed' | 'archived'

export interface ConversationItem {
  id: string
  topic: string
  professional_version: string
  plain_language_version: string
  discussion_points: string[]
  source_refs: string[]
}

export interface ConversationSection {
  key: string
  label: string
  items: ConversationItem[]
}

export interface ConversationWorkflow {
  status: ConversationWorkflowStatus
  version: number
  edited_at?: string | null
  editor_name?: string | null
  editor_id?: string | null
  confirmed_at?: string | null
  confirmed_by?: string | null
  confirmer_id?: string | null
  confirmation_comments?: string | null
  archived_at?: string | null
  archived_by?: string | null
  archiver_id?: string | null
}

export interface ConsentConversation {
  schema_version: string
  module: string
  positioning: '知情谈话辅助'
  patient_context: {
    surgery_name?: string | null
    asa_class?: string | null
    underlying_diseases: string[]
    anesthesia_methods: string[]
  }
  summary: string
  opening_statement: string
  conversation_sections: ConversationSection[]
  closing_checklist: string[]
  workflow: ConversationWorkflow
  disclaimer: string
  trace: {
    mode: string
    generated_at: string
  }
}

export interface ApiResponse<T> {
  code: number
  message: string
  data: T
}

export interface UploadResponse {
  file_id: string
  file_name: string
  file_path: string
}

export interface AnalysisStartResponse {
  task_id: string
  status: string
}

export interface AnalysisResultResponse {
  task_id: string
  status: string
  risk_portrait?: RiskPortrait
  anesthesia_plan?: AnesthesiaPlanRecommendation
  plan_risk_analysis?: PlanRiskAnalysis
  consent_conversation?: ConsentConversation
  error_message?: string
  completed_at?: string
}

export interface AnesthesiaPlanReviewRequest {
  reviewer_name: string
  reviewer_id?: string
  decision: ReviewDecision
  comments?: string
}

export interface AnesthesiaPlanReviewResponse {
  task_id: string
  anesthesia_plan: AnesthesiaPlanRecommendation
}

export interface IndicatorConfirmationRequest {
  reviewer_name: string
  reviewer_id?: string
  decision: IndicatorConfirmationDecision
  comments?: string
}

export interface IndicatorConfirmationResponse {
  task_id: string
  plan_risk_analysis: PlanRiskAnalysis
}

export interface ConversationEditRequest {
  editor_name: string
  editor_id?: string
  summary: string
  opening_statement: string
  conversation_sections: ConversationSection[]
  closing_checklist: string[]
}

export interface ConversationConfirmRequest {
  reviewer_name: string
  reviewer_id?: string
  comments?: string
}

export interface ConversationArchiveRequest {
  archiver_name: string
  archiver_id?: string
}

export interface ConversationResponse {
  task_id: string
  consent_conversation: ConsentConversation
}

export interface TrainingCaseSummary {
  id: string
  title: string
  category: string
  difficulty: string
  estimated_minutes: number
  focus: string[]
  patient_profile: string
  initial_assessment: string
}

export interface TrainingQuestionOption {
  id: string
  text: string
}

export interface TrainingQuestion {
  id: string
  prompt: string
  dimension: string
  options: TrainingQuestionOption[]
}

export interface TrainingCase extends TrainingCaseSummary {
  questions: TrainingQuestion[]
}

export interface TrainingDecisionResult {
  question_id: string
  question: string
  selected_option_id?: string | null
  selected_option_text: string
  score: number
  max_score: number
  critical_error: boolean
  feedback: string
  recommended_option_id: string
}

export interface TrainingReport {
  attempt_id: string
  case_id: string
  case_title: string
  mode: string
  elapsed_seconds: number
  completed_at: string
  overall_score: number
  grade: string
  passed: boolean
  dimension_scores: Record<string, { score: number; max_score: number; percentage: number }>
  critical_errors: Array<{ question_id: string; question: string }>
  decision_results: TrainingDecisionResult[]
  feedback: {
    summary: string
    strengths: string[]
    improvements: string[]
    next_steps: string[]
    mode: string
    llm_error?: string
  }
  disclaimer: string
}

export interface ManagedTrainingOption extends TrainingQuestionOption {
  score: number
  critical_error: boolean
  feedback: string
}

export interface ManagedTrainingQuestion extends Omit<TrainingQuestion, 'options'> {
  max_score: number
  recommended_option: string
  options: ManagedTrainingOption[]
}

export interface ManagedTrainingCase extends TrainingCaseSummary {
  publication_status: 'draft' | 'published' | 'offline'
  questions: ManagedTrainingQuestion[]
}

export interface ManagementClinicalCase {
  task_id: string
  status: string
  created_at?: string | null
  completed_at?: string | null
  file_names: string[]
  patient: {
    age?: number | null
    sex?: string | null
    asa_class?: string | null
    surgery_name?: string | null
  }
  overall_risk_level?: string | null
  has_anesthesia_plan: boolean
  has_plan_risk_analysis: boolean
  has_consent_conversation: boolean
}

export interface KnowledgeDocument {
  id: string
  title: string
  content: string
  tags: string[]
  dimension: string
  source: string
  version: string
  referenced?: boolean
  reference_count?: number
}

export interface KnowledgeDocumentPayload {
  title: string
  content: string
  tags: string[]
  dimension: string
  source: string
  version: string
}
