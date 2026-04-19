from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    queued = "queued"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class AuditDocumentRequest(BaseModel):
    document_text: str = Field(min_length=20, description="Raw contract/SLA text to be audited")
    document_name: str | None = Field(default=None, description="Optional display name")


class AuditSubmissionResponse(BaseModel):
    job_id: str
    status: JobStatus


class PolicyFinding(BaseModel):
    policy_id: str
    policy_name: str
    status: str
    risk_level: str
    evidence: str
    recommendation: str


class AuditReport(BaseModel):
    summary: str
    overall_risk: str
    score: int = Field(ge=0, le=100)
    findings: list[PolicyFinding]
    llm_used: bool
    warnings: list[str] = Field(default_factory=list)


class AuditJobRecord(BaseModel):
    job_id: str
    status: JobStatus
    created_at: datetime
    updated_at: datetime
    document_name: str | None = None
    report: AuditReport | None = None
    error: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class AuditStatusResponse(BaseModel):
    job_id: str
    status: JobStatus
    created_at: datetime
    updated_at: datetime
    document_name: str | None = None
    report: AuditReport | None = None
    error: str | None = None
