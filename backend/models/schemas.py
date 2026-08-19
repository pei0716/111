from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum

class FileType(str, Enum):
    LABORATORY_REPORT = "检验单"
    IMAGING_REPORT = "影像报告"
    ECG_REPORT = "心电图报告"
    ADMISSION_RECORD = "入院记录"
    SURGERY_APPLICATION = "手术申请单"
    PREVIOUS_ANESTHESIA = "既往麻醉记录"

class UploadStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"

class AnalysisStatus(str, Enum):
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class FileUploadResponse(BaseModel):
    file_id: str
    file_name: str
    file_type: str
    file_size: int
    file_path: str
    upload_time: datetime

class FileInfo(BaseModel):
    file_id: str
    file_name: str
    file_type: str
    file_size: int
    upload_time: datetime

class FileListResponse(BaseModel):
    files: List[FileInfo]

class AnalysisStartRequest(BaseModel):
    file_ids: List[str]

class AnalysisStartResponse(BaseModel):
    task_id: str
    status: AnalysisStatus
    created_at: datetime

class AnalysisResultResponse(BaseModel):
    task_id: str
    status: AnalysisStatus
    risk_portrait: Optional[dict] = None
    anesthesia_plan: Optional[dict] = None
    plan_risk_analysis: Optional[dict] = None
    consent_conversation: Optional[dict] = None
    error_message: Optional[str] = None
    completed_at: Optional[datetime] = None

class ReviewDecision(str, Enum):
    APPROVED = "approved"
    REVISION_REQUIRED = "revision_required"

class AnesthesiaPlanReviewRequest(BaseModel):
    reviewer_name: str = Field(min_length=1, max_length=40)
    reviewer_id: Optional[str] = Field(default=None, max_length=40)
    decision: ReviewDecision
    comments: Optional[str] = Field(default=None, max_length=500)

class AnesthesiaPlanReviewResponse(BaseModel):
    task_id: str
    anesthesia_plan: dict

class IndicatorConfirmationDecision(str, Enum):
    CONFIRMED = "confirmed"
    ADJUSTMENT_REQUIRED = "adjustment_required"
    NOT_APPLICABLE = "not_applicable"

class IndicatorConfirmationRequest(BaseModel):
    reviewer_name: str = Field(min_length=1, max_length=40)
    reviewer_id: Optional[str] = Field(default=None, max_length=40)
    decision: IndicatorConfirmationDecision
    comments: Optional[str] = Field(default=None, max_length=500)

class IndicatorConfirmationResponse(BaseModel):
    task_id: str
    plan_risk_analysis: dict

class ConversationItemPayload(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    topic: str = Field(min_length=1, max_length=200)
    professional_version: str = Field(min_length=1, max_length=4000)
    plain_language_version: str = Field(min_length=1, max_length=4000)
    discussion_points: List[str] = Field(min_length=1)
    source_refs: List[str] = Field(min_length=1)

class ConversationSectionPayload(BaseModel):
    key: str = Field(min_length=1, max_length=80)
    label: str = Field(min_length=1, max_length=100)
    items: List[ConversationItemPayload] = Field(min_length=1)

class ConversationEditRequest(BaseModel):
    editor_name: str = Field(min_length=1, max_length=40)
    editor_id: Optional[str] = Field(default=None, max_length=40)
    summary: str = Field(min_length=1, max_length=4000)
    opening_statement: str = Field(min_length=1, max_length=4000)
    conversation_sections: List[ConversationSectionPayload] = Field(min_length=1)
    closing_checklist: List[str] = Field(min_length=1)

class ConversationConfirmRequest(BaseModel):
    reviewer_name: str = Field(min_length=1, max_length=40)
    reviewer_id: Optional[str] = Field(default=None, max_length=40)
    comments: Optional[str] = Field(default=None, max_length=500)

class ConversationArchiveRequest(BaseModel):
    archiver_name: str = Field(min_length=1, max_length=40)
    archiver_id: Optional[str] = Field(default=None, max_length=40)

class ConversationResponse(BaseModel):
    task_id: str
    consent_conversation: dict

class ErrorResponse(BaseModel):
    error_code: int
    error_message: str
    details: Optional[dict] = None

class TrainingEvaluationRequest(BaseModel):
    case_id: str = Field(min_length=1, max_length=100)
    answers: Dict[str, str] = Field(default_factory=dict)
    elapsed_seconds: int = Field(default=0, ge=0, le=24 * 60 * 60)

class TrainingCaseListResponse(BaseModel):
    cases: List[dict]

class TrainingCaseDetailResponse(BaseModel):
    case: dict

class TrainingEvaluationResponse(BaseModel):
    report: dict

class ManagedTrainingOption(BaseModel):
    id: str = Field(min_length=1, max_length=20)
    text: str = Field(min_length=1, max_length=1000)
    score: int = Field(ge=0, le=1000)
    critical_error: bool = False
    feedback: str = Field(min_length=1, max_length=2000)

class ManagedTrainingQuestion(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    prompt: str = Field(min_length=1, max_length=1000)
    dimension: str = Field(min_length=1, max_length=100)
    max_score: int = Field(gt=0, le=1000)
    recommended_option: str = Field(min_length=1, max_length=20)
    options: List[ManagedTrainingOption] = Field(min_length=2)

class ManagedTrainingCaseUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    difficulty: str = Field(min_length=1, max_length=20)
    estimated_minutes: int = Field(ge=1, le=180)
    focus: List[str] = Field(min_length=1)
    patient_profile: str = Field(min_length=1, max_length=4000)
    initial_assessment: str = Field(min_length=1, max_length=4000)
    publication_status: str = Field(min_length=1, max_length=20)
    questions: List[ManagedTrainingQuestion] = Field(min_length=1)

class ManagementClinicalCaseListResponse(BaseModel):
    cases: List[dict]

class ManagementTrainingCaseListResponse(BaseModel):
    cases: List[dict]

class ManagementTrainingCaseResponse(BaseModel):
    case: dict


class KnowledgeDocumentBase(BaseModel):
    """管理端维护的模块二知识条目。"""

    title: str = Field(min_length=1, max_length=300)
    content: str = Field(min_length=1, max_length=20000)
    tags: List[str] = Field(min_length=1, max_length=30)
    dimension: str = Field(min_length=1, max_length=100)
    source: str = Field(min_length=1, max_length=500)
    version: str = Field(min_length=1, max_length=50)


class KnowledgeDocumentCreate(KnowledgeDocumentBase):
    id: str = Field(min_length=1, max_length=100)


class KnowledgeDocumentUpdate(KnowledgeDocumentBase):
    pass


class KnowledgeDocumentResponse(BaseModel):
    document: dict


class KnowledgeDocumentListResponse(BaseModel):
    documents: List[dict]
    dimensions: List[str]
    referenced_document_count: int
