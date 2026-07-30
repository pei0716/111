from pydantic import BaseModel
from typing import Optional, List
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
    error_message: Optional[str] = None
    completed_at: Optional[datetime] = None

class ErrorResponse(BaseModel):
    error_code: int
    error_message: str
    details: Optional[dict] = None