from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status

from app.models.schemas import AuditDocumentRequest, AuditStatusResponse, AuditSubmissionResponse
from app.services.audit_service import AuditService
from app.services.dependencies import get_audit_service

router = APIRouter(prefix="/api/v1", tags=["audit"])


@router.post("/audit-document", response_model=AuditSubmissionResponse, status_code=status.HTTP_202_ACCEPTED)
async def audit_document(
    payload: AuditDocumentRequest,
    background_tasks: BackgroundTasks,
    audit_service: AuditService = Depends(get_audit_service),
) -> AuditSubmissionResponse:
    job_id = await audit_service.submit_job(payload.document_text, payload.document_name)
    background_tasks.add_task(audit_service.run_audit, job_id=job_id, document_text=payload.document_text)
    return AuditSubmissionResponse(job_id=job_id, status="queued")


@router.get("/audit-status/{job_id}", response_model=AuditStatusResponse)
async def audit_status(
    job_id: str,
    audit_service: AuditService = Depends(get_audit_service),
) -> AuditStatusResponse:
    job = await audit_service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return AuditStatusResponse(
        job_id=job.job_id,
        status=job.status,
        created_at=job.created_at,
        updated_at=job.updated_at,
        document_name=job.document_name,
        report=job.report,
        error=job.error,
    )
