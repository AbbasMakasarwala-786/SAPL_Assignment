# Take-Home Assignment: Asynchronous Contract Audit Pipeline

## Context
At SAPL, we process complex third-party documents (like vendor contracts and SLAs) that must be audited against our internal compliance policies before they can be approved.

## The Task
Build an **asynchronous REST API** that accepts a raw text document, runs an AI-driven audit process on it, and returns a compliance report.

## Core Requirements

### 1. Async API Design (FastAPI)
* `POST /api/v1/audit-document`: Accepts the document payload and immediately returns a `job_id` (do not block the thread).
* `GET /api/v1/audit-status/{job_id}`: Returns the current state of the process and the final audit report once completed.

### 2. The AI Workflow
* You must design an LLM-based system that processes the document and evaluates it against company policies.
* **Note:** You have the freedom to design the architecture, determine the necessary steps, and define what policies you are auditing against to demonstrate a realistic enterprise scenario.

### 3. Resilience
* The system should not crash if an LLM call fails or returns unexpected outputs. It should gracefully update the job status.

## Technical Constraints & Guidelines

* **Stack:** Python, FastAPI. You may use any orchestration framework, LLM, or native code you prefer.
* **Architecture:** You can use background tasks or basic async patterns. No need for a real database; in-memory state tracking is fine for this MVP.
* **Evaluation Focus:** We are looking at your system architecture, how you design the AI workflow to handle an ambiguous business problem, your API design, and code hygiene.

## Deliverables

1.  A link to a public **GitHub** repository.
2.  A `README.md` containing instructions to run it locally, an explanation of your architecture and design assumptions, and what you would add to make this production-ready. 
