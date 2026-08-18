---
name: "Speckit Tasks"
description: "Generate dependency-ordered CFA implementation tasks validated against the knowledge base"
argument-hint: "Feature directory or task-generation objective"
agent: "agent"
---

Generate or update implementation tasks using the full `/speckit-tasks` workflow.

Read [knowledge base](../../docs/knowledge-base.md), the feature `spec.md`, and `plan.md` first. Tasks MUST be dependency-ordered, individually verifiable, and cover every applicable requirement from all three sources.

Explicitly include tasks for:

- migrations and synthetic-dataset ingestion;
- deterministic `app/core/` onboarding, eligibility, fee, and decision-contract logic;
- deterministic LangGraph Login, Ingestion/Eligibility, and Fee nodes with no LLM imports;
- FastAPI routes, JWT role enforcement, repository layer, audit logging, cache invalidation, and error contracts;
- Streamlit screens and shared CSS/HTML components;
- bounded Talk to Data LangGraph/LangChain implementation with read-only whitelisted lookups, grounding guardrails, history/reset, and rate limiting;
- pytest unit, API, security, graph-parity, no-LLM-regression, and mocked-OpenAI tests.

Do not leave a knowledge-base requirement unrepresented. End with a coverage matrix mapping knowledge-base requirements to task IDs, and flag any true gap as a blocker.

Task-generation objective:
$ARGUMENTS
