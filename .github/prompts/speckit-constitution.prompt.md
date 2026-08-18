---
name: "Speckit Constitution"
description: "Use when creating or amending the CFA project constitution from the authoritative knowledge base"
argument-hint: "Optional constitutional amendment or additional principle"
agent: "agent"
---

Create or amend the project constitution only. Do not implement application code or modify files outside `.specify/memory/constitution.md`.

Authoritative reference:
- Read and validate against [knowledge base](../../docs/knowledge-base.md) before making constitutional decisions.
- Preserve all current, applicable governance in `.specify/memory/constitution.md`.

Project identity:
- Project: CFA Registration Exercise.
- Ratification date: `2026-08-18`.
- If no constitution exists, start at version `1.0.0`; otherwise apply the appropriate semantic-version increment.

The constitution MUST define testable, non-negotiable principles for:

1. Knowledge-base-first governance: every Speckit artifact and implementation result must be validated against `docs/knowledge-base.md` before it is ready.
2. Deterministic decision integrity: eligibility, fee, and registration rules live only in deterministic `app/core/` code; batch, candidate, and reviewer results must agree for identical inputs.
3. LangGraph orchestration without LLM decisions: Login, Ingestion/Eligibility, and Fee are deterministic LangGraph nodes that delegate to `app/core/` and never call an LLM.
4. Bounded Talk to Data intelligence: LangChain/LangGraph plus the OpenAI API are allowed only in the read-only Talk to Data flow, limited to the documented Router -> Retrieve -> Synthesize -> Guardrail graph and its whitelisted parameterized lookup functions.
5. Security and privacy: parameterized SQL, bcrypt, 60-minute role-bearing JWTs, enforced candidate/staff authorization, environment-only secrets, and PII-safe logs.
6. Auditability and data integrity: auditable decisions, correlation IDs, foreign keys, SQLite WAL, and live reviewer recomputation.
7. Test-first confidence: pytest and pytest-cov, 100% branch coverage of `app/core/` decision logic, mocked LLM tests, and no network/API-key requirement for the test suite.
8. UI and API consistency: Streamlit consumes FastAPI only over HTTP and shares the documented decision contract.

Treat any conflict between this prompt and the knowledge base as a blocker. Resolve it by preserving the knowledge base or deliberately recording a knowledge-base amendment; do not silently choose a different design.

Follow the full `/speckit-constitution` workflow, including template resolution, versioning, the Sync Impact Report, placeholder validation, and governance amendment procedure.

User-supplied amendment request:
$ARGUMENTS
