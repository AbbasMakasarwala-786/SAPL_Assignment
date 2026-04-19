import uuid
from datetime import datetime, timezone

from app.core.policies import POLICY_DEFINITIONS
from app.models.schemas import AuditJobRecord, AuditReport, JobStatus, PolicyFinding
from app.services.job_store import InMemoryJobStore
from app.services.llm_client import GroqAuditClient


class AuditService:
    def __init__(self, job_store: InMemoryJobStore, llm_client: GroqAuditClient):
        self._job_store = job_store
        self._llm_client = llm_client

    async def submit_job(self, document_text: str, document_name: str | None) -> str:
        job_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        job = AuditJobRecord(
            job_id=job_id,
            status=JobStatus.queued,
            created_at=now,
            updated_at=now,
            document_name=document_name,
        )
        await self._job_store.create_job(job)
        return job_id

    async def run_audit(self, job_id: str, document_text: str) -> None:
        await self._job_store.update_status(job_id, JobStatus.processing)

        warnings: list[str] = []
        try:
            report_data = None
            llm_used = False

            if self._llm_client.enabled:
                try:
                    report_data = await self._llm_client.audit_document(document_text)
                    llm_used = True
                except Exception as exc:
                    warnings.append(f"LLM step failed; fallback used: {exc}")

            if report_data is None:
                report_data = self._fallback_audit(document_text)

            findings = [PolicyFinding(**item) for item in report_data["findings"]]
            report = AuditReport(
                summary=report_data["summary"],
                overall_risk=report_data["overall_risk"],
                score=int(report_data["score"]),
                findings=findings,
                llm_used=llm_used,
                warnings=warnings,
            )
            await self._job_store.set_report(job_id, report)
        except Exception as exc:
            await self._job_store.update_status(job_id, JobStatus.failed, error=str(exc))

    async def get_job(self, job_id: str) -> AuditJobRecord | None:
        return await self._job_store.get_job(job_id)

    def _fallback_audit(self, text: str) -> dict:
        normalized = text.lower()
        findings = []

        for policy in POLICY_DEFINITIONS:
            finding = self._evaluate_policy(policy, normalized)
            findings.append(finding)

        risk_weights = {"low": 1, "medium": 2, "high": 3, "critical": 4}
        avg_risk = sum(risk_weights[f["risk_level"]] for f in findings) / len(findings)
        overall_risk = "low"
        if avg_risk >= 3.2:
            overall_risk = "critical"
        elif avg_risk >= 2.5:
            overall_risk = "high"
        elif avg_risk >= 1.8:
            overall_risk = "medium"

        score = max(0, 100 - int((avg_risk - 1) * 25))

        return {
            "summary": "Fallback audit completed using deterministic policy heuristics.",
            "overall_risk": overall_risk,
            "score": score,
            "findings": findings,
        }

    def _evaluate_policy(self, policy: dict, normalized_text: str) -> dict:
        pid = policy["id"]
        pname = policy["name"]

        if pid == "P-001":
            has_encryption = "encrypt" in normalized_text
            has_breach_window = "72 hour" in normalized_text or "72-hour" in normalized_text
            status = "compliant" if has_encryption and has_breach_window else "partially_compliant"
            risk = "medium" if status == "compliant" else "high"
            evidence = "Mentions encryption and 72-hour breach notice" if status == "compliant" else "Missing encryption or 72-hour breach notification language"
            rec = "Add explicit encryption standards and breach reporting within 72 hours."
        elif pid == "P-002":
            has_conf = "confidential" in normalized_text or "nda" in normalized_text
            has_survival = "survive" in normalized_text or "3 year" in normalized_text or "three year" in normalized_text
            status = "compliant" if has_conf and has_survival else "partially_compliant"
            risk = "low" if status == "compliant" else "medium"
            evidence = "Confidentiality and post-termination survival present" if status == "compliant" else "Confidentiality terms present but survival duration is unclear"
            rec = "State confidentiality survival period of at least 3 years after termination."
        elif pid == "P-003":
            has_unlimited = "unlimited liability" in normalized_text
            status = "non_compliant" if has_unlimited else "compliant"
            risk = "high" if has_unlimited else "low"
            evidence = "Contains unlimited liability clause" if has_unlimited else "No unlimited liability clause detected"
            rec = "Cap liability to a negotiated multiple of annual contract value."
        elif pid == "P-004":
            has_cause = "termination for cause" in normalized_text
            has_convenience = "termination for convenience" in normalized_text
            has_notice_30 = "30 day" in normalized_text or "30-day" in normalized_text
            status = "compliant" if has_cause and has_convenience and has_notice_30 else "partially_compliant"
            risk = "medium" if status == "partially_compliant" else "low"
            evidence = "Cause, convenience, and <=30 day notice found" if status == "compliant" else "Termination rights or notice period are incomplete"
            rec = "Include termination for convenience with no more than 30 days notice."
        else:
            has_law = "governing law" in normalized_text
            has_dispute = "arbitration" in normalized_text or "dispute" in normalized_text
            status = "compliant" if has_law and has_dispute else "not_mentioned"
            risk = "low" if status == "compliant" else "medium"
            evidence = "Governing law and dispute process are defined" if status == "compliant" else "No clear governing law/dispute mechanism"
            rec = "Add governing law and dispute resolution mechanism (court or arbitration)."

        return {
            "policy_id": pid,
            "policy_name": pname,
            "status": status,
            "risk_level": risk,
            "evidence": evidence,
            "recommendation": rec,
        }
