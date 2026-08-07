from fastapi import APIRouter, HTTPException

from models.schemas import (
    TrainingCaseDetailResponse,
    TrainingCaseListResponse,
    TrainingEvaluationRequest,
    TrainingEvaluationResponse,
)
from services.training_service import training_service

router = APIRouter(prefix="/training", tags=["培训端"])


@router.get("/cases", response_model=TrainingCaseListResponse)
async def list_training_cases():
    return TrainingCaseListResponse(cases=training_service.list_cases())


@router.get("/cases/{case_id}", response_model=TrainingCaseDetailResponse)
async def get_training_case(case_id: str):
    case = training_service.get_case(case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="训练病例不存在")
    return TrainingCaseDetailResponse(case=case)


@router.post("/attempts/evaluate", response_model=TrainingEvaluationResponse)
async def evaluate_training_attempt(request: TrainingEvaluationRequest):
    try:
        report = training_service.evaluate(
            request.case_id,
            request.answers,
            request.elapsed_seconds,
        )
    except KeyError:
        raise HTTPException(status_code=404, detail="训练病例不存在")
    return TrainingEvaluationResponse(report=report)


@router.get("/attempts/{attempt_id}", response_model=TrainingEvaluationResponse)
async def get_training_report(attempt_id: str):
    report = training_service.get_report(attempt_id)
    if report is None:
        raise HTTPException(status_code=404, detail="训练报告不存在")
    return TrainingEvaluationResponse(report=report)
