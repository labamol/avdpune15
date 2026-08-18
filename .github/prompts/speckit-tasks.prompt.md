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

Cover every knowledge-base requirement applicable to the requested feature. For each knowledge-base requirement that is intentionally out of scope, state why it is not applicable rather than creating unrelated whole-application work. End with a coverage matrix mapping applicable requirements to task IDs and out-of-scope requirements to their rationale; flag any true gap as a blocker.

Task-generation objective:
$ARGUMENTS
