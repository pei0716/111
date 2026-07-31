from fastapi import APIRouter, BackgroundTasks, UploadFile, File, Form, HTTPException
from typing import List
from datetime import datetime
import uuid
import logging

from models.schemas import (
    FileUploadResponse, FileListResponse, FileInfo,
    AnalysisStartRequest, AnalysisStartResponse,
    AnalysisResultResponse, AnalysisStatus,
    AnesthesiaPlanReviewRequest, AnesthesiaPlanReviewResponse
)
from services.file_service import file_storage_service
from services.module_service import module_one_service, module_two_service, module_three_service
from config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

task_storage = {}


async def run_analysis_task(task_id: str, file_paths: List[str]):
    try:
        preoperative_assessment = await module_one_service.parse_files(file_paths)
        logger.info(f"模块一执行完成: {task_id}")

        risk_portrait = await module_two_service.analyze_risk(preoperative_assessment)
        logger.info(f"模块二执行完成: {task_id}")

        anesthesia_plan = await module_three_service.recommend_plan(risk_portrait)
        logger.info(f"模块三执行完成: {task_id}")

        task_storage[task_id].update({
            'status': AnalysisStatus.COMPLETED,
            'risk_portrait': risk_portrait,
            'anesthesia_plan': anesthesia_plan,
            'completed_at': datetime.now()
        })
    except Exception as e:
        logger.exception(f"分析任务执行失败: {task_id} - {str(e)}")
        task_storage[task_id].update({
            'status': AnalysisStatus.FAILED,
            'error_message': str(e),
            'completed_at': datetime.now()
        })

@router.post("/files/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    file_type: str = Form(...)
):
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="仅支持PDF格式文件")
        
        file_content = await file.read()
        
        if len(file_content) > settings.max_file_size:
            raise HTTPException(status_code=400, detail=f"文件大小超过限制，最大{settings.max_file_size / 1024 / 1024}MB")
        
        metadata = await file_storage_service.save_file(file_content, file.filename, file_type)
        
        logger.info(f"文件上传成功: {metadata['file_id']} - {metadata['file_name']}")
        
        return FileUploadResponse(
            file_id=metadata['file_id'],
            file_name=metadata['file_name'],
            file_type=metadata['file_type'],
            file_size=metadata['file_size'],
            file_path=metadata['file_path'],
            upload_time=metadata['upload_time']
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"文件上传失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"文件上传失败: {str(e)}")

@router.get("/files/list", response_model=FileListResponse)
async def list_files():
    try:
        files = file_storage_service.list_files()
        return FileListResponse(files=files)
    except Exception as e:
        logger.error(f"文件列表查询失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"文件列表查询失败: {str(e)}")

@router.post("/analysis/start", response_model=AnalysisStartResponse)
async def start_analysis(request: AnalysisStartRequest, background_tasks: BackgroundTasks):
    try:
        if not request.file_ids:
            raise HTTPException(status_code=400, detail="请至少上传一个文件")
        
        file_paths = []
        for file_id in request.file_ids:
            file_path = file_storage_service.get_file_path(file_id)
            if not file_path:
                raise HTTPException(status_code=404, detail=f"文件不存在: {file_id}")
            file_paths.append(file_path)
        
        task_id = str(uuid.uuid4())
        task_storage[task_id] = {
            'status': AnalysisStatus.PROCESSING,
            'created_at': datetime.now(),
            'file_paths': file_paths
        }
        
        logger.info(f"分析任务启动: {task_id}")

        background_tasks.add_task(run_analysis_task, task_id, file_paths)
        
        return AnalysisStartResponse(
            task_id=task_id,
            status=AnalysisStatus.PROCESSING,
            created_at=task_storage[task_id]['created_at']
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"分析任务启动失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"分析任务启动失败: {str(e)}")

@router.get("/analysis/status/{task_id}")
async def get_analysis_status(task_id: str):
    try:
        if task_id not in task_storage:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        task = task_storage[task_id]
        
        return {
            "task_id": task_id,
            "status": task['status'],
            "created_at": task['created_at'],
            "completed_at": task.get('completed_at')
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"分析状态查询失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"分析状态查询失败: {str(e)}")

@router.get("/analysis/result/{task_id}", response_model=AnalysisResultResponse)
async def get_analysis_result(task_id: str):
    try:
        if task_id not in task_storage:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        task = task_storage[task_id]
        
        return AnalysisResultResponse(
            task_id=task_id,
            status=task['status'],
            risk_portrait=task.get('risk_portrait'),
            anesthesia_plan=task.get('anesthesia_plan'),
            error_message=task.get('error_message'),
            completed_at=task.get('completed_at')
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"分析结果查询失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"分析结果查询失败: {str(e)}")


@router.post(
    "/analysis/plan/{task_id}/review",
    response_model=AnesthesiaPlanReviewResponse
)
async def review_anesthesia_plan(task_id: str, request: AnesthesiaPlanReviewRequest):
    if task_id not in task_storage:
        raise HTTPException(status_code=404, detail="任务不存在")

    task = task_storage[task_id]
    if task['status'] != AnalysisStatus.COMPLETED or not task.get('anesthesia_plan'):
        raise HTTPException(status_code=409, detail="麻醉方案尚未生成完成")

    reviewer_name = request.reviewer_name.strip()
    if not reviewer_name:
        raise HTTPException(status_code=400, detail="审核医生姓名不能为空")
    if request.decision.value == "revision_required" and not (request.comments or '').strip():
        raise HTTPException(status_code=400, detail="标记为需修改时必须填写修改意见")

    reviewed_at = datetime.now()
    review_status = (
        "approved" if request.decision.value == "approved" else "revision_required"
    )
    task['anesthesia_plan']['review'] = {
        'status': review_status,
        'decision': request.decision.value,
        'reviewer_name': reviewer_name,
        'reviewer_id': request.reviewer_id.strip() if request.reviewer_id else None,
        'comments': request.comments.strip() if request.comments else None,
        'reviewed_at': reviewed_at.isoformat()
    }
    module_three_service.save_plan(task['anesthesia_plan'])
    logger.info(f"麻醉方案审核完成: {task_id} - {review_status} - {reviewer_name}")

    return AnesthesiaPlanReviewResponse(
        task_id=task_id,
        anesthesia_plan=task['anesthesia_plan']
    )
