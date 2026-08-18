---
name: "Speckit Plan"
description: "Create a CFA technical plan aligned with the knowledge-base architecture and implementation boundaries"
argument-hint: "Feature directory or planning objective"
agent: "agent"
---

Create or update the technical plan using the full `/speckit-plan` workflow.

Read [knowledge base](../../docs/knowledge-base.md) first and use it as the architecture contract. The plan MUST align with:

- Python, FastAPI, Streamlit-over-HTTP, raw parameterized `sqlite3`, SQLite WAL/foreign keys, and Alembic raw-SQL migrations;
- the deterministic `app/core/` rule engine and three zero-LLM LangGraph nodes: Login, Ingestion/Eligibility, and Fee;
- LangChain/LangGraph/OpenAI use only in the bounded, read-only Talk to Data flow;
- role-based JWT access control, audit logging, caching, Pydantic validation, pytest, and the documented UI/API contract.

Identify data-model changes, API routes, module boundaries, migrations, tests, observability, and rollback/error handling. Do not place LLM logic in `app/core/` or deterministic agent nodes.

Before finalizing, add a knowledge-base validation summary showing how each applicable technical constraint and non-negotiable boundary is satisfied.

Planning objective:
$ARGUMENTS
