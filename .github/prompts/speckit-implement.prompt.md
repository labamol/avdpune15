---
name: "Speckit Implement"
description: "Implement CFA tasks with mandatory validation against the knowledge base"
argument-hint: "Feature directory or implementation scope"
agent: "agent"
---

Execute the requested implementation using the full `/speckit-implement` workflow.

Before each task group, read [knowledge base](../../docs/knowledge-base.md) with the relevant `spec.md`, `plan.md`, and `tasks.md`. The knowledge base is a mandatory implementation gate.

Non-negotiable implementation constraints:

- Keep `app/core/` pure, deterministic, and independent of LangGraph, LangChain, and OpenAI.
- Login, Ingestion/Eligibility, and Fee LangGraph nodes delegate to `app/core/` and never call an LLM.
- Only Talk to Data uses LangChain/LangGraph/OpenAI; it stays read-only, bounded to whitelisted parameterized lookups, grounded, and unable to affect decisions.
- Preserve the documented API, data model, role-based JWT controls, audit trail, caching behavior, UI contract, and pytest requirements.
- Run the narrowest relevant test after each substantive change, then run the required final test set.

Before marking any task complete, validate the implementation and tests against the knowledge base. Treat mismatches as blockers: repair code or deliberately amend the knowledge base and record why. Do not push Git changes unless the user explicitly requests it.

Implementation scope:
$ARGUMENTS
