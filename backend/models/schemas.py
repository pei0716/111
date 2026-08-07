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
