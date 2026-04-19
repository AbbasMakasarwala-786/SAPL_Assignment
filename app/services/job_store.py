import asyncio
from datetime import datetime, timezone

from app.models.schemas import AuditJobRecord, JobStatus


class InMemoryJobStore:
    def __init__(self) -> None:
        self._jobs: dict[str, AuditJobRecord] = {}
        self._lock = asyncio.Lock()

    async def create_job(self, job: AuditJobRecord) -> None:
        async with self._lock:
            self._jobs[job.job_id] = job

    async def get_job(self, job_id: str) -> AuditJobRecord | None:
        async with self._lock:
            return self._jobs.get(job_id)

    async def update_status(self, job_id: str, status: JobStatus, error: str | None = None) -> None:
        async with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.status = status
            job.error = error
            job.updated_at = datetime.now(timezone.utc)

    async def set_report(self, job_id: str, report) -> None:
        async with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.report = report
            job.status = JobStatus.completed
            job.error = None
            job.updated_at = datetime.now(timezone.utc)
