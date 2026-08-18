---
name: "Speckit Analyze"
description: "Perform a read-only CFA cross-artifact analysis against spec, plan, tasks, constitution, and the knowledge base"
argument-hint: "Feature directory or analysis context"
agent: "agent"
---

Run the full `/speckit-analyze` workflow. This operation is strictly read-only: do not change `spec.md`, `plan.md`, `tasks.md`, source code, tests, or the knowledge base.

Read these governing sources before analysis:

1. `.specify/memory/constitution.md` — non-negotiable.
2. [knowledge base](../../docs/knowledge-base.md) — mandatory product and technical baseline.
3. The feature's `spec.md`, `plan.md`, and `tasks.md`.

In addition to standard cross-artifact analysis, identify and report as CRITICAL any artifact that conflicts with these knowledge-base boundaries:

- eligibility/fee rules are deterministic `app/core/` code;
- Login, Ingestion/Eligibility, and Fee LangGraph nodes are deterministic and contain no LLM calls;
- Talk to Data is the only LLM-backed feature and remains read-only, bounded, grounded, and restricted to whitelisted parameterized lookups;
- role-based JWT access, SQLite/Alembic, FastAPI/Streamlit separation, auditability, caching, and pytest requirements match the knowledge base.

Produce the normal structured analysis report, coverage summary, constitution alignment results, knowledge-base alignment results, unmapped tasks, and next actions. Do not hallucinate missing sections; report facts only. Offer remediation ideas but do not apply changes.

Analysis context:
$ARGUMENTS
