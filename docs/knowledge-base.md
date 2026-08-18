# CFA Registration Exercise Knowledge Base

## Purpose

This document is the working reference for the November 2026 exam-registration exercise. It records verified requirements and dataset facts separately from assumptions that need product confirmation. Update this document whenever a rule, interpretation, or data finding changes.

## Source Material

- `CFA_Live_Exercise_Registration_Requirement (1).docx`
- `CFA_Live_Exercise_Registration_Dataset (1).xlsx`

The supplied dataset is synthetic. It contains the sheets `Candidates`, `Attempt History`, and `Registration Requests`.

## Product Scope

The application must provide three capabilities that use the same eligibility and fee logic:

1. Batch processing for every registration request, including a decision, reason, fee, and aggregate summary.
2. A candidate experience for account creation, login, registration submission, and an immediate result.
3. A reviewer experience to find an existing candidate and inspect their decision.

Authentication should remain simple. Single sign-on, email verification, and password resets are out of scope.

## Verified Business Rules

### Exam Progression

| Requested level | Requirement |
| --- | --- |
| Level I | Candidate has completed a degree or has equivalent professional experience. |
| Level II | Candidate has passed Level I. |
| Level III | Candidate has passed Level II. |

The November 2026 exam date is November 16, 2026. The program has three sequential levels: Level I, Level II, and Level III.

### Attempts And Retakes

- A candidate may attempt one level at most six times in total.
- After an unsuccessful attempt, the candidate must wait at least 180 days before retaking that same level.
- A candidate cannot register for a level they have already passed.
- Historic passes and failures are provided by the `Attempt History` sheet.

### Registration Fees

| Registration date | Base fee |
| --- | ---: |
| On or before July 15, 2026 | $900 |
| July 16 through September 15, 2026 | $1,200 |
| September 16 through October 15, 2026 | $1,500 |
| After October 15, 2026 | Registration is not accepted. |

### Waivers

- `SCHOLAR25`: 25% off the applicable fee for scholarship recipients.
- `PARTNER100`: $100 off the applicable fee for employees of partner organizations.
- Waiver codes only apply to existing candidates whose registration request already carries a code; a code is never applied if it is absent from the request.
- New candidates created through the UI have no waiver option and always pay the full applicable fee.
- If a request carries more than one waiver code, apply only the first code listed in the `waiver_codes` field; ignore any additional codes.

### Candidate Identity And Onboarding

- Existing candidates are identified by their dataset `candidate_id`, which must be unique.
- New candidates created through the UI do not receive a dataset `candidate_id`; enforce uniqueness on the `(name, country)` pair instead, and generate a new unique candidate ID on account creation.
- Account creation only collects the `degree_or_experience` flag (yes/no). No further onboarding fields (GPA, experience duration, supporting documents) are required.
- A newly created account starts with no exam history, so it is eligible only for Level I, subject to the degree/experience rule.

### Money Handling

- All fees are in USD.
- Round the final fee to 2 decimal places.
- The final fee is never negative; floor at $0.00.

## Decision Contract

Every registration evaluation should return a structured result rather than only a boolean.

| Field | Meaning |
| --- | --- |
| `decision` | `eligible` or `ineligible` |
| `reason_codes` | One or more stable codes that explain the outcome |
| `fee_tier` | `early`, `standard`, `late`, or `not_applicable` |
| `base_fee` | Fee before waivers |
| `discounts` | Applied waiver codes and monetary deductions |
| `final_fee` | Amount due; `0` when ineligible |
| `assumptions_applied` | Any rule interpretation needed for the result |

Reason codes (all applicable codes are returned together; a request is not limited to one):

- `ELIGIBLE`
- `REGISTRATION_CLOSED`
- `DEGREE_OR_EXPERIENCE_REQUIRED`
- `PREREQUISITE_NOT_PASSED`
- `RETAKE_WAIT_REQUIRED`
- `ATTEMPT_LIMIT_REACHED`
- `ALREADY_PASSED`
- `UNKNOWN_CANDIDATE`

The batch processor, candidate UI, and reviewer UI must call the same evaluation function to guarantee consistent decisions.

## Dataset Profile

| Entity | Count |
| --- | ---: |
| Candidates | 350 |
| Candidates with degree or experience | 262 |
| Candidates without degree or experience | 88 |
| Historical attempts | 349 |
| Historic passes | 208 |
| Historic failures | 141 |
| Registration requests | 309 |

### Registration Requests

| Requested level | Count |
| --- | ---: |
| Level I | 161 |
| Level II | 97 |
| Level III | 51 |

| Waiver codes | Count |
| --- | ---: |
| None | 203 |
| `PARTNER100` | 60 |
| `SCHOLAR25` | 43 |
| Both codes | 3 |

All 309 requests point to the November 2026 window, and every request references an existing candidate.

## Baseline Batch Analysis

The following results use these confirmed interpretations:

- A deadline date is inclusive through the end of that calendar date, in the application timezone.
- The retake wait is exactly 180 days from the failed exam date.
- A candidate cannot register for a level they have already passed.
- Any failed eligibility rule makes a request ineligible, and all applicable reason codes are returned.
- Supplied waiver codes are treated as authorized; only the first listed code on a request is applied.

| Outcome | Count |
| --- | ---: |
| Eligible | 224 |
| Ineligible | 85 |
| Expected revenue | $244,400.00 |

Eligible registrations by fee tier: 92 early, 81 standard, and 51 late.

Independent rule failures are not mutually exclusive:

| Rule failure | Requests |
| --- | ---: |
| Degree or experience required | 46 |
| Retake waiting period | 30 |
| Previous level not passed | 12 |
| Already passed the requested level | 2 |
| Attempt limit reached | 0 |
| Registration after October 15 | 0 |

Five requests fail both the degree/experience and retake-wait rules. All applicable reason codes must be returned together for those requests.

## Confirmed Product Decisions

| Topic | Decision |
| --- | --- |
| Deadline timezone | Deadlines are inclusive through the end of the stated calendar date, in the application timezone. |
| Retake wait | Exactly 180 days from the failed exam date, not calendar months. |
| Waiver authorization | Waiver codes only apply to existing candidates whose request already carries a code; codes are trusted as-is (no separate entitlement check). New candidates never have a waiver option. |
| Combined waivers | Only the first waiver code listed on a request is applied; any additional codes are ignored. |
| Repeat registration after a pass | Not allowed; a request for an already-passed level is ineligible with reason `ALREADY_PASSED`. |
| Multiple failures | Return every applicable reason code; no single primary reason is required. |
| New-candidate onboarding | Only the `degree_or_experience` flag is collected; no other fields. |
| Candidate identity | Existing candidates use their unique dataset `candidate_id`. New candidates are made unique by `(name, country)` and receive a newly generated candidate ID. |
| Money handling | USD, rounded to 2 decimal places, floored at $0.00. |

## Assumptions Requiring Confirmation

| Topic | Current working assumption | Why it matters |
| --- | --- | --- |
| Tie-break when multiple waiver codes exist | Apply whichever code appears first in the `waiver_codes` field; the other listed code is ignored. | 3 dataset requests carry both `SCHOLAR25` and `PARTNER100`. The product decision confirms only one code is ever applied, but not which one takes priority — this ordering is still an assumption, not a confirmed rule. |
| Unrecognized waiver code | Treat as no waiver (full applicable fee) and log a warning; do not reject the registration. | The requirement only defines `SCHOLAR25` and `PARTNER100`. A typo'd or future code should not silently fail the whole request. |

## Technical Architecture

### Stack

| Layer | Choice | Reason |
| --- | --- | --- |
| Language | Python | Single language across agents, API, UI, and batch job. |
| Orchestration | LangGraph (`StateGraph` + SQLite-backed checkpointer) | Explicit control-flow graph; session/thread state survives a process restart. |
| Agent framework | LangChain | Tool binding, structured output parsing, and the OpenAI chat model wrapper. |
| LLM provider | OpenAI API (via `ChatOpenAI`) | Used only where natural language is genuinely needed; never used to compute money or eligibility. |
| API layer | FastAPI | The single entry point. Streamlit, the reviewer view, and the batch trigger all call FastAPI over HTTP, so every caller gets identical decisions. |
| UI | Streamlit | Candidate registration flow and the reviewer lookup, as two views/pages of one app, calling FastAPI exclusively — no direct import of agent/service code. |
| Persistence | SQLite, accessed via raw `sqlite3` + parameterized SQL (no ORM) | Tables mirror the dataset: `candidates`, `attempt_history`, `registration_requests`, `decisions_audit`, `sessions`/auth tables. Matches the explicit "SQL3" stack choice. |
| Schema management | Alembic, with raw-SQL migrations (`op.execute(...)`) rather than ORM models | Gives versioned, repeatable schema changes without requiring SQLAlchemy models on top of raw `sqlite3`. |
| Auth | JWT (stateless bearer tokens) + bcrypt-hashed passwords | Chosen over server-side sessions; no revocation/blacklist is implemented, which is an accepted tradeoff since auth is explicitly "not the focus". |
| Cache | LangChain LLM cache (`SQLiteCache`) + an in-process read-through cache for candidate/history lookups | Cuts LLM cost/latency and avoids re-querying the DB for the same candidate within a session; kept SQLite-only to avoid adding Redis as new infrastructure. |
| Dependency management | `requirements.txt` + a plain virtual environment | Simplest setup for the live build; no lockfile tool overhead. |
| Logging | `structlog`/`python-json-logger` over stdlib `logging` | Structured, correlation-id-tagged application and audit logs. |

### Confirmed Technical Stack Decisions

| Decision | Choice | Note |
| --- | --- | --- |
| Database access | Raw `sqlite3` + parameterized SQL | No ORM; all queries are hand-written and parameterized to avoid SQL injection. |
| Streamlit ↔ FastAPI | HTTP calls only | Streamlit never imports agent/service modules directly; it is purely an API client, same as the reviewer and batch callers. |
| LangGraph persistence | SQLite-backed checkpointer | Conversational/session state for a candidate survives an API process restart. |
| Authentication | JWT-based stateless tokens, bcrypt password hashing | Simple by design. Known tradeoff: without a server-side session table there is no true token revocation/logout; acceptable given auth is explicitly out of scope for rigor. |
| Dependency management | `requirements.txt` + venv | No Poetry/uv; kept to the minimum needed to run the exercise. |
| Schema management | Alembic | Applied as raw-SQL migrations against the hand-written schema, not ORM-model-driven migrations. |

### Core Design Decision: LLM Only Where It Cannot Cause Harm

Only the Login/Onboarding agent has a conversational LLM step, and only for candidate-facing dialogue and free-text-to-structured-field extraction. Eligibility and Fee are implemented as **plain deterministic function nodes with no LLM in the decision path**, matching the requirement that these two agents be rule-based and deterministic. An optional LLM "explainer" step may phrase the final structured decision in natural language for the UI, but it never changes `decision`, `reason_codes`, or `final_fee` — those fields are computed by code and passed to the LLM as read-only context for phrasing only, then re-validated against the original values before being returned.

### Agents (LangGraph Nodes)

**Agent 1 — Login/Onboarding Agent**
- Resolves an existing candidate by `candidate_id`, or starts new-candidate creation.
- For a new candidate: collects only the `degree_or_experience` flag (yes/no), enforces uniqueness on `(name, country)`, generates a new unique `candidate_id`, and writes the record to the `candidates` table.
- For an existing candidate: loads the candidate row and their `attempt_history` from the DB (cached, see below).
- LLM use is limited to turning free-text candidate input ("yes I have a degree") into the structured `degree_or_experience: bool` field via function-calling with a strict schema; the extracted value is validated before any DB write.
- Guardrail: if extraction is ambiguous or fails schema validation, re-prompt the candidate up to 2 times, then fall back to a plain form-style deterministic parser (no LLM).

**Agent 2 — Eligibility Agent**
- Pure deterministic rule engine (no LLM). Reuses the single `evaluate_eligibility(candidate, history, request)` function shared with the batch job.
- Applies, in order: registration-closed check, degree/experience check (Level I), prerequisite-passed check (Level II/III), already-passed check, attempt-limit check (6), and 180-day retake-wait check.
- Returns **all** applicable `reason_codes`, not just the first failure.
- Writes the decision (not yet the fee) to `decisions_audit` for traceability, along with the rule-set version.

**Agent 3 — Fee Agent**
- Pure deterministic calculation (no LLM). Only runs when Agent 2's decision is `eligible`; otherwise short-circuits to `final_fee = 0.00`, `fee_tier = not_applicable`.
- Determines the fee tier from the registration timestamp (early/standard/late/closed), applies at most one waiver code (first-listed code on the request; unrecognized codes are ignored with a logged warning), and rounds to 2 decimal places in USD, floored at $0.00.
- Appends the fee result to the same `decisions_audit` row written by Agent 2.

### LangGraph Flow

```mermaid
flowchart TD
    start([Session start / candidate request]) --> login[Agent 1: Login / Onboarding]
    login -->|empty or invalid input| reprompt[Guardrail: re-prompt or deterministic fallback]
    reprompt --> login
    login --> eligibility[Agent 2: Eligibility Rule Engine]
    eligibility -->|ineligible| response[Response Node: compose result]
    eligibility -->|eligible| fee[Agent 3: Fee Calculation]
    fee --> response
    response --> log[Structured + Audit Logging]
    log --> finish([Return decision to caller])
```

The same graph executes for the candidate UI, the reviewer lookup (entering directly with a known `candidate_id`, skipping new-account creation), and the batch job (one graph invocation per `Registration Requests` row, run without a chat session).

### Guardrails

- **No LLM-computed money or eligibility values.** These fields come only from deterministic code; any LLM output is validated against a Pydantic schema and cross-checked to equal the code-computed values before being returned.
- **Least-privilege tools.** The Login agent can only call candidate lookup/create tools; it cannot call the fee or eligibility tools directly.
- **Prompt-injection defense.** Candidate free text is never concatenated into a system prompt; it is only passed as user-turn content, and the system prompt instructs the model to ignore any embedded instructions and to only extract the requested field.
- **Structured output enforcement.** All LLM calls use OpenAI function-calling/structured output; on schema-validation failure, retry up to a fixed limit, then fall back to a deterministic template or parser.
- **Fail-safe on LLM outage.** If the OpenAI API is unavailable, Agents 2 and 3 are unaffected (no LLM dependency); Agent 1 falls back to a plain deterministic form flow so the pipeline still produces a decision.
- **Secrets handling.** The OpenAI API key is read from environment/secret storage only, never logged or included in prompts returned to the client.
- **PII-safe logging.** Candidate name and country are masked/hashed in application logs; the audit log stores the candidate ID and decision facts needed for review, not raw personal fields beyond what is already in the dataset.

### Session Reset

Each candidate session is a LangGraph thread (`thread_id`) tied to the SQLite-backed checkpointer. A `POST /session/{id}/reset` FastAPI endpoint clears that thread's checkpoint state (or issues a new `thread_id` and marks the old one closed) and logs a `SESSION_RESET` event with the prior thread id. Resetting never deletes DB-persisted candidate/decision records — only the in-progress conversational state. This is independent of the JWT auth token: resetting a conversation does not require, and does not perform, a login/logout.

### Empty/Invalid Candidate Response Handling

- A blank or whitespace-only candidate message never reaches the LLM. The graph increments an `empty_response_count` in session state and returns a deterministic re-prompt message.
- After 3 consecutive empty/invalid responses, the session ends gracefully with a `SESSION_ABORTED` log entry and a clear message to the candidate, rather than looping indefinitely or erroring.
- The same guard applies if the LLM itself returns an empty or non-schema-conforming response: treated as a failed extraction, retried, then deterministically templated.

### Caching

- **LLM response cache:** LangChain `set_llm_cache(SQLiteCache(...))` avoids re-billing/re-latency for repeated identical extraction prompts, using the same SQLite engine as the rest of the app.
- **Candidate/history read cache:** an in-process read-through cache keyed by `candidate_id`, invalidated immediately on any write to `candidates` or `attempt_history`, so the Eligibility Agent never sees stale data after Agent 1 writes a new candidate.
- **Decision idempotency cache:** the reviewer lookup for the same `candidate_id` reuses the most recent `decisions_audit` row instead of recomputing, unless the underlying data changed since it was written.

### Application & Audit Logging

- Every graph run is tagged with a single correlation id (the LangGraph `thread_id` / batch row id), propagated through all three agents' log lines.
- Application logs (technical): node entered/exited, duration, LLM call made (model, token count, cache hit/miss), retries, and errors — JSON-structured, PII-masked.
- Audit logs (business): one row per decision in `decisions_audit` with candidate id, requested level, timestamp, all reason codes, fee tier, final fee, rule-set version, and whether any waiver was applied — this is the record used for the reviewer view and the summary report.
- Log levels follow standard severity (`DEBUG`/`INFO`/`WARNING`/`ERROR`); guardrail fallbacks and empty-response aborts log at `WARNING`, not `ERROR`, since they are handled paths.

### Open Items Before Build

- Confirm tie-break order for the rare dual-waiver-code requests (currently: first-listed code wins).
- Confirm behavior for a waiver code outside `{SCHOLAR25, PARTNER100}` (currently: ignored, logged, full fee).
- Confirm whether the reviewer lookup endpoint requires JWT auth at all, or is treated as an internal/staff tool with no login (not yet specified).

## Test Coverage Priorities

The dataset covers prerequisite, degree/experience, retake-wait, all fee tiers, individual waivers, combined waivers, and deadline-date requests. Add synthetic tests for gaps:

- Sixth attempt accepted and seventh attempt rejected.
- Registration on October 16 rejected.
- Exact 180-day retake boundary accepted; one day earlier rejected.
- July 15, September 15, and October 15 cutoffs, including late-day timestamps.
- Only the first of multiple waiver codes is applied; the rest are ignored.
- A new candidate's registration never accepts a waiver code, even if one is submitted.
- Re-registration for a level the candidate has already passed is rejected with `ALREADY_PASSED`.
- A request failing multiple rules returns every applicable reason code.
- New-candidate account creation only requires the `degree_or_experience` flag.
- Duplicate `(name, country)` rejected for new-candidate creation; duplicate dataset `candidate_id` rejected for existing candidates.
- Fee results are USD, rounded to 2 decimals, and never negative.
- Batch, candidate, and reviewer evaluations producing identical structured results.

## Change Log

| Date | Change | Status |
| --- | --- | --- |
| 2026-08-18 | Initial knowledge base created from the supplied requirement document and dataset analysis. | Active |
| 2026-08-18 | Resolved waiver entitlement, single-waiver-code, 180-day retake wait, already-passed rule, onboarding scope, candidate identity, and money handling. Recomputed baseline analysis. | Active |
| 2026-08-18 | Added the technical architecture: LangGraph orchestration with 3 agents (Login/Onboarding, Eligibility, Fee), guardrails, session reset, empty-response handling, caching, and application/audit logging. | Active |
| 2026-08-18 | Locked the technical stack: Python, FastAPI, SQLite via raw `sqlite3`, Streamlit (HTTP client of FastAPI), LangGraph with a SQLite-backed checkpointer, JWT auth, `requirements.txt`, and Alembic for schema management. | Active |