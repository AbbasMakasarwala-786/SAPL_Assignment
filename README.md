# SAPL Take-Home: Async Contract Audit Pipeline

This project implements an asynchronous FastAPI service that audits raw contract text against internal compliance policies, using Groq via `langchain_groq` with resilient fallback logic.

## Implemented APIs

- `POST /api/v1/audit-document`
  - Accepts raw document text and optional document name.
  - Immediately returns `202 Accepted` with a `job_id`.
  - Processing runs in the background.

- `GET /api/v1/audit-status/{job_id}`
  - Returns job lifecycle state: `queued`, `processing`, `completed`, `failed`.
  - Includes final report once complete.

## Architecture

- `app/main.py`: FastAPI bootstrap.
- `app/api/v1/audit.py`: REST endpoints.
- `app/services/job_store.py`: in-memory async job state tracking.
- `app/services/audit_service.py`: orchestration of audit workflow.
- `app/services/llm_client.py`: Groq LLM integration via `langchain_groq`.
- `app/core/policies.py`: enterprise policy definitions used for audit checks.
- `sample_docs/vendor_contract_sample.txt`: document you can test with.

### AI Workflow

1. Job submitted and persisted in-memory with `queued` state.
2. Background task moves job to `processing`.
3. LLM evaluates document against five defined enterprise policies.
4. Output is parsed as strict JSON.
5. If LLM fails or returns malformed output, deterministic fallback audit executes.
6. Job finalizes as `completed` with report, or `failed` if unrecoverable.

## Resilience

- LLM failures do not crash the API.
- LLM parse errors are handled gracefully.
- Fallback policy engine ensures report generation without model dependency.
- Failures are captured per job (`status=failed`, `error` message).

## Setup

### 1. Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
copy .env.example .env
```

Set your Groq key in `.env`:

```env
GROQ_API_KEY=your_actual_key
GROQ_MODEL=llama-3.3-70b-versatile
LLM_ENABLED=true
```

### 3. Run API

```bash
uvicorn app.main:app --reload
```

## Usage Example

### Submit a job

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/audit-document" ^
  -H "Content-Type: application/json" ^
  -d "{\"document_name\":\"vendor_contract_sample.txt\",\"document_text\":\"...paste document text...\"}"
```

### Check status

```bash
curl "http://127.0.0.1:8000/api/v1/audit-status/<job_id>"
```

## Run Tests

```bash
pytest -q
```

## Production-Readiness Next Steps

- Replace in-memory store with Redis/PostgreSQL.
- Use queue workers (Celery/RQ/Arq) for durable async processing.
- Add auth, rate limiting, and request size controls.
- Add structured observability (OpenTelemetry + centralized logging).
- Add policy versioning and evaluator explainability traces.
- Add stronger output guarantees with JSON schema constrained decoding.
