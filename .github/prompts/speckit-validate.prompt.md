---
name: "Speckit Knowledge-Base Validation"
description: "Validate Speckit artifacts or implementation work against the CFA authoritative knowledge base"
argument-hint: "Artifact paths, feature directory, or implementation scope to validate"
agent: "agent"
---

Perform a strict, non-destructive validation of the requested artifacts against [knowledge base](../../docs/knowledge-base.md).

Read the knowledge base first. Then inspect the supplied `spec.md`, `plan.md`, `tasks.md`, source code, tests, or feature directory. Report findings first, ordered by severity.

Validate at minimum:

- business rules, decision states, data-derived expectations, fees, waivers, and reason codes;
- deterministic `app/core/` source-of-truth boundary;
- three zero-LLM LangGraph pipeline nodes;
- Talk to Data as the only LLM capability, bounded/read-only/grounded/whitelisted;
- API and authorization contract;
- SQLite/Alembic data model and audit requirements;
- FastAPI/Streamlit separation;
- pytest and required coverage/test scenarios;
- logging, cache invalidation, session/reset behavior, and security guardrails.

For every finding, provide the affected artifact, the missing or conflicting knowledge-base requirement, impact, and a concrete remediation. If there are no conflicts, say so and identify any residual test or verification gaps. Do not change files unless explicitly asked.

Validation scope:
$ARGUMENTS
