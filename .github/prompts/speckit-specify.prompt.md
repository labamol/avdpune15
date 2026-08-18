---
name: "Speckit Specify"
description: "Create a CFA feature specification that is complete and validated against the authoritative knowledge base"
argument-hint: "Feature or change to specify"
agent: "agent"
---

Create or update the requested feature specification using the full `/speckit-specify` workflow.

Before writing, read [knowledge base](../../docs/knowledge-base.md). It is authoritative. The resulting `spec.md` MUST preserve all applicable:

- business rules, fees, waivers, deadlines, 180-day retake wait, attempt limits, and reason codes;
- decision contract, data model, user/staff roles, API behavior, audit rules, and reviewer live-recompute behavior;
- deterministic LangGraph pipeline boundaries and Talk to Data's read-only, bounded LLM architecture;
- non-functional, security, UX, testing, and migration requirements.

Write user stories, acceptance criteria, edge cases, requirements, and assumptions that are testable. Do not create a requirement that conflicts with the knowledge base. If the requested feature changes a confirmed decision, explicitly identify the required knowledge-base amendment and treat it as a blocker until reconciled.

After producing `spec.md`, validate it against the knowledge base and list every relevant knowledge-base requirement covered, intentionally out of scope, or unresolved.

Requested feature:
$ARGUMENTS
