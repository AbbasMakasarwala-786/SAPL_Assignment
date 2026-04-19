import json
import re
from typing import Any

from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq

from app.core.config import Settings
from app.core.policies import policies_as_markdown


class GroqAuditClient:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._client = None
        if settings.llm_enabled_and_configured:
            self._client = ChatGroq(
                groq_api_key=settings.groq_api_key,
                model_name=settings.groq_model,
                temperature=0,
            )

    @property
    def enabled(self) -> bool:
        return self._client is not None

    async def audit_document(self, document_text: str) -> dict[str, Any]:
        if not self._client:
            raise RuntimeError("Groq LLM client is not configured")

        prompt = f"""
You are an enterprise contract compliance auditor.
Evaluate the document against these policies:
{policies_as_markdown()}

Return ONLY valid JSON with this schema:
{{
  "summary": "string",
  "overall_risk": "low|medium|high|critical",
  "score": 0-100,
  "findings": [
    {{
      "policy_id": "string",
      "policy_name": "string",
      "status": "compliant|partially_compliant|non_compliant|not_mentioned",
      "risk_level": "low|medium|high|critical",
      "evidence": "short quote or exact observation",
      "recommendation": "specific remediation"
    }}
  ]
}}

Document:
{document_text}
"""

        response = await self._client.ainvoke([HumanMessage(content=prompt)])
        return self._parse_json(response.content)

    def _parse_json(self, content: str) -> dict[str, Any]:
        content = content.strip()

        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        match = re.search(r"\{[\s\S]*\}", content)
        if not match:
            raise ValueError("LLM returned non-JSON content")
        return json.loads(match.group(0))
