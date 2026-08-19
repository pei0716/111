from pathlib import Path
from datetime import datetime

from fastapi import APIRouter, HTTPException

from api.files import task_storage
from models.schemas import (
    ManagementClinicalCaseListResponse,
    ManagementTrainingCaseListResponse,
    ManagementTrainingCaseResponse,
    ManagedTrainingCaseUpdate,
    KnowledgeDocumentCreate,
    KnowledgeDocumentListResponse,
    KnowledgeDocumentResponse,
    KnowledgeDocumentUpdate,
)
from services.training_service import training_service
from services.file_service import file_storage_service
from services.knowledge_service import knowledge_service

router = APIRouter(prefix="/management", tags=["管理端"])


@router.get("/clinical-cases", response_model=ManagementClinicalCaseListResponse)
async def list_clinical_cases():
    cases = []
    linked_files = set()
    for task_id, task in task_storage.items():
        overview = (task.get("risk_portrait") or {}).get("patient_overview") or {}
        status = task.get("status")
        file_paths = [Path(path) for path in task.get("file_paths", [])]
        linked_files.update(str(path.resolve()) for path in file_paths)
        cases.append({
            "task_id": task_id,
            "status": status.value if hasattr(status, "value") else str(status),
            "created_at": task.get("created_at"),
            "completed_at": task.get("completed_at"),
            "file_names": [path.name for path in file_paths],
            "patient": {
                "age": overview.get("age"),
                "sex": overview.get("sex"),
                "asa_class": overview.get("asa_class"),
                "surgery_name": overview.get("surgery_name"),
            },
            "overall_risk_level": (task.get("risk_portrait") or {}).get(
                "overall_risk_level"
            ),
            "has_anesthesia_plan": bool(task.get("anesthesia_plan")),
            "has_plan_risk_analysis": bool(task.get("plan_risk_analysis")),
            "has_consent_conversation": bool(task.get("consent_conversation")),
        })
    storage_dir = Path(file_storage_service.storage_path)
    if storage_dir.is_dir():
        for path in storage_dir.glob("*.pdf"):
            if str(path.resolve()) in linked_files:
                continue
            modified_at = datetime.fromtimestamp(path.stat().st_mtime)
            cases.append({
                "task_id": f"upload:{path.name}",
                "status": "uploaded",
                "created_at": modified_at,
                "completed_at": None,
                "file_names": [path.name],
                "patient": {
                    "age": None,
                    "sex": None,
                    "asa_class": None,
                    "surgery_name": None,
                },
                "overall_risk_level": None,
                "has_anesthesia_plan": False,
                "has_plan_risk_analysis": False,
                "has_consent_conversation": False,
            })
    cases.sort(
        key=lambda item: (
            item["created_at"].isoformat()
            if hasattr(item.get("created_at"), "isoformat")
            else str(item.get("created_at") or "")
        ),
        reverse=True,
    )
    return ManagementClinicalCaseListResponse(cases=cases)


@router.get("/training-cases", response_model=ManagementTrainingCaseListResponse)
async def list_managed_training_cases():
    return ManagementTrainingCaseListResponse(cases=training_service.list_managed_cases())


@router.get(
    "/training-cases/{case_id}",
    response_model=ManagementTrainingCaseResponse,
)
async def get_managed_training_case(case_id: str):
    case = training_service.get_managed_case(case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="培训病例不存在")
    return ManagementTrainingCaseResponse(case=case)


@router.put(
    "/training-cases/{case_id}",
    response_model=ManagementTrainingCaseResponse,
)
async def update_managed_training_case(
    case_id: str,
    request: ManagedTrainingCaseUpdate,
):
    try:
        case = training_service.update_managed_case(case_id, request.model_dump())
    except KeyError:
        raise HTTPException(status_code=404, detail="培训病例不存在")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return ManagementTrainingCaseResponse(case=case)


@router.get("/knowledge", response_model=KnowledgeDocumentListResponse)
async def list_knowledge_documents():
    try:
        return knowledge_service.list_documents()
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/knowledge", response_model=KnowledgeDocumentResponse, status_code=201)
async def create_knowledge_document(request: KnowledgeDocumentCreate):
    try:
        document = knowledge_service.create(request.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"document": document}


@router.put("/knowledge/{document_id}", response_model=KnowledgeDocumentResponse)
async def update_knowledge_document(document_id: str, request: KnowledgeDocumentUpdate):
    try:
        document = knowledge_service.update(document_id, request.model_dump())
    except KeyError:
        raise HTTPException(status_code=404, detail="知识条目不存在")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"document": document}


@router.delete("/knowledge/{document_id}", status_code=204)
async def delete_knowledge_document(document_id: str):
    try:
        knowledge_service.delete(document_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="知识条目不存在")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
