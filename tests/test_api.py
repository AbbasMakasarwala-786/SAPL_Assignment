import time

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_submit_and_fetch_audit_job() -> None:
    payload = {
        "document_name": "sample.txt",
        "document_text": (
            "This contract includes confidentiality terms and governing law. "
            "It includes unlimited liability and no 72 hour breach notification."
        ),
    }

    submit = client.post("/api/v1/audit-document", json=payload)
    assert submit.status_code == 202
    body = submit.json()
    assert "job_id" in body
    job_id = body["job_id"]

    final = None
    for _ in range(20):
        resp = client.get(f"/api/v1/audit-status/{job_id}")
        assert resp.status_code == 200
        state = resp.json()
        if state["status"] in {"completed", "failed"}:
            final = state
            break
        time.sleep(0.1)

    assert final is not None
    assert final["status"] == "completed"
    assert final["report"] is not None
    assert len(final["report"]["findings"]) == 5


def test_unknown_job_returns_404() -> None:
    resp = client.get("/api/v1/audit-status/not-a-real-id")
    assert resp.status_code == 404
