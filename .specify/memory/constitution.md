<!--
Sync Impact Report
Version change: placeholder scaffold -> 1.0.0
Modified principles: Rule-Driven Decision Making, Explainability and Auditability, Local-First and Minimal Scope, Data Quality and Validation, Human Review and User-Focused Operations
Added sections: Additional Constraints, Development Workflow
Removed sections: template placeholder sections and bracketed tokens
Deferred TODOs: none
-->

# Candidate Registration Eligibility Constitution

## Core Principles

### I. Rule-Driven Decision Making
The application MUST determine eligibility using explicit, testable business rules rather than ad hoc logic or model-driven guessing. Eligibility outcomes for each candidate registration MUST be computed according to the defined rules and precedence: INELIGIBLE takes precedence over MANUAL REVIEW, which takes precedence over ELIGIBLE. If LangGraph or another agentic layer is used, it MUST only support workflow orchestration, explanation, or summary tasks and MUST NOT replace the rule engine for final eligibility decisions.

### II. Explainability and Auditability
Every candidate registration MUST have a clear outcome, a business-readable reason, and the list of triggered rules that led to that outcome. The system MUST preserve both the original automated assessment and any reviewer decision or comment for manual review cases. All logic that affects candidate disposition MUST be traceable and reviewable for compliance and debugging.

### III. Local-First and Minimal Scope
This project is a Phase 1 local-first implementation focused on processing a single .xlsx file containing 100 synthetic candidate registration records. The system MUST remain intentionally narrow and MUST NOT expand into enterprise integration, production deployment, dashboards, mobile interfaces, or unrelated analytics functionality. The product scope MUST stay limited to candidate registration eligibility processing and review.

### IV. Data Quality and Validation
The application MUST validate required columns and required values before processing each record. Invalid rows MUST be saved separately for review instead of silently failing or blocking the whole file. Missing, malformed, or ambiguous data MUST be detected early, reported clearly, and handled consistently so that the processing remains auditable.

### V. Human Review and User-Focused Operations
Applications classified as MANUAL REVIEW MUST enter a shared review queue for Operations Reviewers. Reviewers MUST be able to approve or reject a record and add a comment while preserving the original automated assessment. Registration Analysts MUST be able to process the dataset, inspect outcomes, search candidate registrations, and review business reasoning without navigating complex or unnecessary workflows.

## Additional Constraints

- The application MUST be implemented in Python.
- Excel ingestion MUST use pandas and openpyxl.
- The user interface MUST use Streamlit for the Phase 1 experience.
- The local persistence layer MUST use SQLite.
- Automated testing MUST use pytest.
- Database column names and model fields MUST use snake_case.
- The project MUST support one input file at a time and is NOT required to support multi-file ingestion in Phase 1.
- The system MUST process the supplied synthetic candidate registration dataset and is not required to support generic enterprise imports.
- The application MUST prioritize correctness, clarity, and testability over feature breadth.
- The project MUST explicitly exclude dashboards and charts, natural-language data querying, enterprise authentication, payment gateway integration, advanced reporting, mobile support, and production deployment from Phase 1 scope.
- LangGraph MAY be used as the orchestration layer for upload, validation, evaluation, persistence, and review workflow coordination; it MUST remain lightweight, explicit, and non-authoritative for final eligibility decisions.

## Development Workflow

- All critical eligibility rules MUST be implemented with explicit unit and integration tests before production use.
- The development process MUST favor small, reviewable changes over large, opaque rewrites.
- Invalid rows MUST be isolated and tracked for review instead of being silently dropped.
- Candidate outcomes MUST be displayed with visible triggered rules and clear business-readable reasons.
- The team MUST keep the application simple and maintainable, with a strong preference for direct rule logic over unnecessary abstractions.
- Streamlit screens MUST remain minimal but functional for analyst and reviewer use cases.
- Any assumption that is not explicitly defined by the BRD MUST be recorded and treated as a project assumption for review.

## Governance

This Constitution governs the project’s design, implementation, and review choices. It supersedes informal preferences when a choice affects project scope, reliability, or auditing. Any material change to project direction MUST be documented, reviewed, and reflected in the constitution before the team proceeds with implementation changes that depend on it.

The project MUST remain aligned with the following non-negotiable standards:

- Rule-driven processing is the default decision mechanism for candidate eligibility.
- Explainability is required for every decision.
- Human review remains the path for exception cases.
- Data validation is required before persistence.
- Local, minimal, and testable solutions are preferred over broad platform complexity.
- Scope discipline is mandatory: the project MUST avoid unrelated enterprise features and broad automation claims.

Amendments to this Constitution MUST:

- Identify the exact principle, policy, or scope change being amended.
- Record the rationale for the amendment.
- Update the version number according to the versioning policy.
- Confirm that affected implementation, tests, and process artifacts remain aligned.

Version policy:

- MAJOR: backward-incompatible governance or principle changes
- MINOR: new principle or materially expanded direction
- PATCH: clarifying edits, wording fixes, and non-semantic refinements

Compliance review:

- All substantive changes MUST be checked against business rules, scope boundaries, and the project standards in this constitution.
- The team MUST ensure that the implementation remains explainable, auditable, and consistent with the local-first Phase 1 goal.

**Version**: 1.0.0 | **Ratified**: 2026-08-13 | **Last Amended**: 2026-08-13
