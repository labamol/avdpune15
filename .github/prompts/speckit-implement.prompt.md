---
name: "Speckit Implement"
description: "Implement CFA tasks with mandatory validation against the knowledge base"
argument-hint: "Feature directory or implementation scope"
agent: "agent"
---

Execute the active feature's implementation using the full `/speckit-implement` workflow.

## Resolve The Active Work

1. From the Spec Kit workspace root, read `.specify/feature.json` to locate the active feature.
2. Read that feature's `spec.md`, `plan.md`, `tasks.md`, `research.md`, `data-model.md`,
	 `contracts/`, and `quickstart.md`.
3. Read [knowledge base](../../docs/knowledge-base.md) and the workspace constitution at
	 `.specify/memory/constitution.md` before the first implementation task and before every phase.
4. Implement application code only in this repository (`avdpune15/`); do not edit Spec Kit design
	 artifacts unless a deliberate documentation reconciliation is required.

The knowledge base is a mandatory implementation gate. If an artifact conflicts with it, stop
the affected work. Repair the implementation or deliberately amend the knowledge base, record the
reason, and revalidate the affected artifacts before continuing.

## Execute Tasks Reliably

- Process unchecked tasks in dependency order. Respect the phase order and only parallelize tasks
	marked `[P]` when their prerequisites are complete and they do not edit the same files.
- Read the task's referenced source file, contract, model, and relevant rule before editing.
- Use the exact implementation paths in `tasks.md`; create missing modules only when the task or
	approved plan identifies them.
- Mark a task `[x]` only after its implementation and the narrowest focused test or validation
	have passed. Leave it unchecked if validation fails or is blocked.
- After each user-story phase, run that story's independent test criterion. After the final phase,
	run the full pytest suite and required coverage command.
- Keep commits local if a commit is appropriate. Do not run `git push` unless the user explicitly
	asks to push.

## Non-Negotiable Architecture Boundaries

- Keep `app/core/` pure, deterministic, and independent of LangGraph, LangChain, and OpenAI.
- Login, Ingestion/Eligibility, and Fee are the only deterministic LangGraph decision agents.
	They delegate to `app/core/`; they never calculate rules independently or call an LLM.
- Auxiliary response/audit nodes may only compose or record an already-computed decision; they
	cannot alter a decision, reason code, fee tier, discount, or final fee.
- Only Talk to Data may use LangChain, LangGraph LLM nodes, or OpenAI. It is read-only, bounded
	to Router -> Retrieve -> Synthesize -> Guardrail, and may call only the documented parameterized
	lookup functions. It must never generate SQL, mutate business data, or influence a decision.
- Preserve the documented API, data model, role-based JWT controls, audit trail, cache
	invalidation, error envelope, UI contract, and pytest requirements.

## Validation Gates

- Run the narrowest relevant test after each substantive edit.
- Maintain 100% branch coverage for `app/core/onboarding.py` and `app/core/rules/`.
- Run API contract, authorization, graph/core parity, no-LLM import regression, batch-baseline,
	reviewer recompute, Talk to Data grounding/no-mutation, and UI smoke tests when their related
	task group is complete.
- Ensure the test suite uses temporary databases and mocked ChatOpenAI/OpenAI only; it must not
	need network access or a real API key.
- Before completion, validate implementation and tests against the knowledge base, constitution,
	`spec.md`, `plan.md`, and `tasks.md`. Treat every discrepancy as a blocker until reconciled.

## Completion Report

Report completed and remaining task IDs, validation commands and outcomes, coverage outcome,
knowledge-base validation status, any deliberate documentation amendment, and local Git status.
State explicitly that no push was performed unless the user asked for one.

Implementation scope:
$ARGUMENTS
