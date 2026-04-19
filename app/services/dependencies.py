from functools import lru_cache

from app.core.config import get_settings
from app.services.audit_service import AuditService
from app.services.job_store import InMemoryJobStore
from app.services.llm_client import GroqAuditClient


@lru_cache(maxsize=1)
def _build_service() -> AuditService:
    settings = get_settings()
    store = InMemoryJobStore()
    llm_client = GroqAuditClient(settings)
    return AuditService(store, llm_client)


def get_audit_service() -> AuditService:
    return _build_service()
