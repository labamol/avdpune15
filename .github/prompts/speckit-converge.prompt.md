---
name: "Speckit Converge"
description: "Append CFA implementation gap tasks after validating code against spec, plan, tasks, constitution, and the knowledge base"
argument-hint: "Feature directory or convergence context"
agent: "agent"
---

Run the full `/speckit-converge` workflow only after `/speckit-implement` has been run for the current feature.

Read these sources before assessing implementation:

1. The feature's `spec.md`, `plan.md`, and `tasks.md` — implementation intent.
2. `.specify/memory/constitution.md` — non-negotiable governance.
3. [knowledge base](../../docs/knowledge-base.md) — mandatory product and technical baseline.

Assess the current codebase against all applicable requirements. Treat knowledge-base conflicts as findings even when they are not expressed clearly enough in a feature artifact. At minimum assess:

- deterministic `app/core/` rules and LangGraph Login, Ingestion/Eligibility, and Fee orchestration parity;
- the rule, decision-contract, data-model, API, audit, caching, security, and UI requirements relevant to the feature;
- Talk to Data's LangChain/LangGraph read-only bounded flow, grounding, whitelisted parameterized lookups, history/reset, and rate limit when that feature is in scope;
- pytest coverage and all required rule/API/security/graph tests relevant to the feature.

Respect the append-only contract: the only allowed write is a new `## Phase N: Convergence` section appended to `tasks.md`. Do not modify existing tasks, feature artifacts, application code, tests, the constitution, or the knowledge base. If the implementation is fully converged, leave `tasks.md` byte-for-byte unchanged.

For each appended task, trace it to the relevant spec, plan, task, constitution principle, or knowledge-base requirement. Report the standard convergence findings before appending tasks.

Convergence context:
$ARGUMENTS
