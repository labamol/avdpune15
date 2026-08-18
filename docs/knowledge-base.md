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

## Business Features

| Feature | Description | Primary actor | Screen(s) |
| --- | --- | --- | --- |
| Candidate sign up | Create an account by supplying name, country, email/password, and the `degree_or_experience` flag only. | Candidate | Login / Sign Up |
| Candidate login | Authenticate with email/password and receive a JWT. | Candidate | Login / Sign Up |
| Registration submission | Choose an exam level and, if an existing dataset candidate, an optional waiver code. | Candidate | Registration |
| Real-time decision | Immediate eligibility decision, reason codes, and fee, using the same logic as the batch run. | Candidate | Registration |
| Reviewer lookup | Find any existing dataset candidate and see their profile, history, and latest decision. | Reviewer/staff | Reviewer |
| Batch processing run | Evaluate every row in the registration requests data and produce a summary. | Staff | Batch & Summary |
| Decision summary report | Counts by decision category and total expected revenue. | Staff | Batch & Summary |
| Session reset | Clear an in-progress conversational session without touching stored data. | Candidate/staff | Available from any authenticated screen |
| Audit trail | Every decision (batch, candidate, or reviewer-triggered) is recorded for later review. | System (backend only) | Not a screen; backs the Reviewer and Batch screens |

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

## Data Model

SQLite tables, created and versioned through Alembic raw-SQL migrations (no ORM models):

| Table | Key columns | Notes |
| --- | --- | --- |
| `candidates` | `candidate_id` (TEXT, PK), `name`, `country`, `degree_or_experience` (`Yes`/`No`), `email` (nullable, unique), `password_hash` (nullable), `source` (`dataset`/`ui`), `created_at` | Candidates *are* the users; no separate `users` table. A partial unique index on `(name, country) WHERE source = 'ui'` enforces the confirmed new-candidate identity rule without constraining the pre-loaded dataset rows. |
| `attempt_history` | `id` (INTEGER, PK autoincrement), `candidate_id` (FK), `level`, `exam_date`, `result` (`Pass`/`Fail`) | Loaded from the `Attempt History` sheet; also grows as an audit of any future attempts. |
| `registration_requests` | `request_id` (PK), `candidate_id` (FK), `requested_level`, `exam_window`, `registration_timestamp`, `waiver_codes` (nullable), `source` (`dataset`/`ui`) | Seeded from the `Registration Requests` sheet for the batch run; UI-submitted registrations are appended with `source = 'ui'`. |
| `decisions_audit` | `id` (PK autoincrement), `candidate_id` (FK), `request_id` (nullable FK), `requested_level`, `decision`, `reason_codes` (JSON array as TEXT), `fee_tier`, `base_fee`, `discount_amount`, `final_fee`, `rule_version`, `source` (`batch`/`candidate_ui`/`reviewer`), `created_at` | One row per evaluation; this is the record the Reviewer and Batch & Summary screens read from. |

LangGraph's SQLite-backed checkpointer manages its own internal tables for conversational/session state; these are not hand-designed and are not part of the business schema above.

SQLite is opened with `PRAGMA foreign_keys = ON` and `PRAGMA journal_mode = WAL` so foreign keys are enforced and concurrent reads do not block on writes.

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

### Architecture Principle: Deterministic Rule Engine First, Agentic Flow Wraps It

The eligibility and fee logic is built as a standalone, deterministic Python module with **no LangChain or LangGraph dependency at all** (`app/core/rules/`). This is the single source of truth: it is unit-tested in isolation, and every caller — batch job, LangGraph agent node, API endpoint — calls into it rather than re-implementing any part of it.

The LangGraph agentic flow is a thin orchestration layer on top of that core: its job is session handling, conversation, and routing, not deciding eligibility or money. Only the Login/Onboarding agent has a conversational LLM step, used solely for candidate-facing dialogue and free-text-to-structured-field extraction (e.g., turning "yes I have a degree" into `degree_or_experience: true`). An optional LLM "explainer" step may phrase the already-computed decision in natural language for the UI, but it never changes `decision`, `reason_codes`, or `final_fee` — those are computed by the deterministic core and re-validated against the LLM's output before being returned.

```mermaid
flowchart LR
    subgraph core["Deterministic Core — app/core/rules (no LLM, no LangGraph)"]
        E[eligibility.py]
        F[fees.py]
    end
    subgraph agentic["Agentic Orchestration — LangGraph + LangChain"]
        A1[Agent 1: Login / Onboarding]
        A2[Agent 2: Eligibility Node]
        A3[Agent 3: Fee Node]
    end
    Batch[Batch Job] --> core
    A1 --> A2
    A2 -->|calls| E
    A2 --> A3
    A3 -->|calls| F
```

Because both the batch path and the agentic path call the identical `eligibility.py`/`fees.py` functions, identical decisions are guaranteed by construction rather than by convention. The batch job may call the core module directly (fastest path, no LLM cost for ~300+ rows) or run through the graph in a no-chat "batch mode" that skips the conversational Login node; either way it must still go through the same core functions as Agents 2 and 3.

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

### API Specification

All requests/responses are JSON. Errors use a standard envelope: `{"error": {"code": "...", "message": "..."}}`.

| Method & path | Auth | Purpose | Key request fields | Key response fields |
| --- | --- | --- | --- | --- |
| `POST /auth/signup` | None | Create a new candidate account | `name`, `country`, `degree_or_experience`, `email`, `password` | `candidate_id`, `access_token` |
| `POST /auth/login` | None | Authenticate an existing account | `email`, `password` | `access_token`, `candidate_id` |
| `POST /session/reset` | JWT | Clear the caller's LangGraph thread/checkpoint state | *(none)* | `thread_id` (new) |
| `POST /registrations` | JWT | Submit a registration; runs the Eligibility and Fee agents | `requested_level`, `waiver_code` (optional; ignored for new candidates per the confirmed rule) | `decision`, `reason_codes`, `fee_tier`, `base_fee`, `discounts`, `final_fee` |
| `GET /reviewer/candidates/{candidate_id}` | Open item — see below | Look up an existing candidate's profile, history, and latest decision | *(path param only)* | candidate profile, `attempt_history`, latest `decisions_audit` row |
| `POST /batch/run` | Open item — see below | Run the deterministic core over every `registration_requests` row | *(none)* | `run_id`, counts by decision, total revenue |
| `GET /batch/summary/{run_id}` | Open item — see below | Retrieve a previously computed batch summary | *(path param only)* | counts by decision, total revenue, per-row decisions |
| `GET /health` | None | Liveness/readiness check | *(none)* | `status: ok` |

### Backend Service Modules

```
app/
  api/            FastAPI routers: auth.py, registrations.py, reviewer.py, batch.py, health.py
  agents/         LangGraph graph.py, nodes/login_node.py, nodes/eligibility_node.py, nodes/fee_node.py, nodes/response_node.py
  core/
    rules/        eligibility.py, fees.py  — deterministic engine, zero LangChain/LangGraph imports
    schemas.py    Pydantic models: DecisionResult, RegistrationRequest, CandidateProfile
  db/             connection.py (sqlite3 + WAL/foreign_keys pragmas), candidates_repo.py, attempts_repo.py, requests_repo.py, decisions_repo.py
  auth/           security.py (bcrypt hashing), jwt.py (encode/decode/expiry)
  cache/          llm_cache.py, read_through.py
  logging/        logger.py (structured JSON logger + correlation-id middleware)
migrations/       Alembic env.py + versions/*.py (raw-SQL migrations)
ui/               Streamlit app — see UI Screens & Styling below
tests/            test_rules_eligibility.py, test_rules_fees.py, test_api_*.py, test_agents_graph.py
```

`app/core/rules/` must never import `langchain` or `langgraph`; `app/agents/` depends on `app/core/rules/`, never the reverse.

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

### Non-Functional & Structural Requirements

| Category | Requirement |
| --- | --- |
| Correctness | Every decision is traceable to a specific rule/reason code; the deterministic core has full branch coverage in tests. |
| Consistency | Batch, candidate UI, and reviewer produce identical `decision`/`reason_codes`/`final_fee` for the same inputs, because they call the same core functions. |
| Security (OWASP-aligned) | Parameterized SQL only, never string-built queries; bcrypt password hashing; JWTs signed with a server-side secret from an environment variable with a short expiry; Pydantic validation at every API boundary; PII masked in application logs; no LLM-generated value is trusted for money or eligibility. |
| Performance | The core-only batch path evaluates ~309+ rows without any LLM call; interactive LLM latency is isolated to the Login/Onboarding step only. |
| Reliability | Batch processing, reviewer lookups, and rule evaluation keep working even if the OpenAI API is unreachable, since only the conversational layer depends on it. |
| Observability | Every request carries one correlation id across API, agent, and DB log lines; `decisions_audit` is a queryable audit trail. |
| Portability | Runs locally against a single SQLite file; no external service is required except the OpenAI API for the conversational layer. |
| Data integrity | Foreign keys enforced between `attempt_history`/`registration_requests`/`decisions_audit` and `candidates` via `PRAGMA foreign_keys = ON`. |

### Technical Constraints

- Python 3.11+ recommended for current typing and performance; single local machine for the live demo.
- SQLite is single-writer: run in WAL mode (`PRAGMA journal_mode = WAL`) and keep write transactions short so reads are not blocked.
- Streamlit re-runs its script top-to-bottom on every interaction; all session-scoped values (JWT, `thread_id`, `empty_response_count`) must live in `st.session_state`, never in module-level variables.
- FastAPI and Streamlit run as two separate local processes (`uvicorn` and `streamlit run`); Streamlit needs the API base URL from an environment variable, and FastAPI needs CORS enabled for local cross-origin calls.
- No CFA system access is available or required; the supplied synthetic dataset is the only external data source.
- Alembic is configured for raw-SQL migrations (`op.execute(...)`) against the SQLite file, not ORM `autogenerate`.
- The OpenAI API key is supplied via environment variable only; the app must still start and serve batch/reviewer/rule-evaluation requests in a degraded, core-only mode if the key is absent.

### Open Items Before Build

- Confirm tie-break order for the rare dual-waiver-code requests (currently: first-listed code wins).
- Confirm behavior for a waiver code outside `{SCHOLAR25, PARTNER100}` (currently: ignored, logged, full fee).
- Confirm whether the reviewer lookup endpoint requires JWT auth at all, or is treated as an internal/staff tool with no login (not yet specified). The same question applies to `POST /batch/run` and `GET /batch/summary/{run_id}`.

## UI Screens & Styling

The UI is a Streamlit multipage app, but goes beyond default widgets by injecting a shared stylesheet and small reusable HTML components — Streamlit supports this via `st.markdown(html, unsafe_allow_html=True)`.

```
ui/
  Home.py                Landing page; redirects to Login if not authenticated
  pages/
    1_Login.py           Log in / create account
    2_Register.py        Candidate registration submission + decision result
    3_Reviewer.py         Reviewer candidate lookup
    4_Batch_Summary.py    Batch run + summary dashboard
  assets/
    styles.css            Shared stylesheet, loaded once per page
  components/
    badges.py              reason_code_badge(code), decision_banner(decision), fee_breakdown_card(base, discount, final)
```

### Screens

1. **Login / Sign Up** (`pages/1_Login.py`) — tabs for "Log In" and "Create Account". Log In posts to `/auth/login`; Create Account collects name, country, email, password, and the `degree_or_experience` radio button, then posts to `/auth/signup`. Rendered inside a centered `<div class="auth-card">` styled by `styles.css`; invalid credentials or a duplicate `(name, country)`/`candidate_id` show a styled inline error banner.
2. **Candidate Registration** (`pages/2_Register.py`) — requires a JWT in `st.session_state`. A level selector (Level I/II/III) and a waiver-code field that is disabled (with a tooltip explaining why) for newly created candidates, per the confirmed no-waiver-for-new-candidates rule. Submitting posts to `/registrations` and renders the shared `decision_banner` (green for eligible, red for ineligible), one `reason_code_badge` pill per returned reason code, and — only when eligible — the `fee_breakdown_card`. A "Start Over" button posts to `/session/reset`.
3. **Reviewer Lookup** (`pages/3_Reviewer.py`) — a candidate-id search box calling `GET /reviewer/candidates/{candidate_id}`. Renders the candidate's profile, an attempt-history table with pass/fail badges, and the latest decision using the exact same `decision_banner`/`fee_breakdown_card` components as the candidate screen, proving the rendering (and underlying logic) is identical. An unknown id shows a neutral "not found" info banner, not an error state.
4. **Batch & Summary** (`pages/4_Batch_Summary.py`) — a "Run Batch" button calling `POST /batch/run`, then a row of summary cards (eligible count, ineligible count, total expected revenue, counts per fee tier) plus a full results table with a CSV download via `st.download_button`.

### Styling Reference

```css
.decision-banner { padding: 0.75rem 1rem; border-radius: 0.5rem; font-weight: 600; }
.decision-banner--eligible { background: #e6f4ea; color: #1e7e34; border: 1px solid #1e7e34; }
.decision-banner--ineligible { background: #fdecea; color: #b3261e; border: 1px solid #b3261e; }
.reason-badge { display: inline-block; padding: 0.15rem 0.6rem; margin: 0.15rem; border-radius: 999px; background: #eef1f6; font-size: 0.8rem; }
.auth-card { max-width: 420px; margin: 2rem auto; padding: 1.5rem; border-radius: 0.75rem; box-shadow: 0 1px 4px rgba(0,0,0,0.12); }
```

```html
<div class="decision-banner decision-banner--eligible">
  <span>ELIGIBLE</span>
</div>
<span class="reason-badge">RETAKE_WAIT_REQUIRED</span>
```

Color is always paired with a text label (never color alone) for accessibility, and every screen loads the same `styles.css` and the same `components/badges.py` functions, so styling can never diverge between the candidate, reviewer, and batch views.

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
- Core-vs-agentic parity: calling `eligibility.py`/`fees.py` directly produces the same `decision`/`reason_codes`/`final_fee` as running the full LangGraph flow for the same input.
- API contract tests: each endpoint returns its documented response shape and correct HTTP status codes (200/400/401/404).
- Streamlit smoke tests: each page renders without exception given a mocked API response.
- WAL-mode check: a concurrent read does not error while a write transaction is open.

## Change Log

| Date | Change | Status |
| --- | --- | --- |
| 2026-08-18 | Initial knowledge base created from the supplied requirement document and dataset analysis. | Active |
| 2026-08-18 | Resolved waiver entitlement, single-waiver-code, 180-day retake wait, already-passed rule, onboarding scope, candidate identity, and money handling. Recomputed baseline analysis. | Active |
| 2026-08-18 | Added the technical architecture: LangGraph orchestration with 3 agents (Login/Onboarding, Eligibility, Fee), guardrails, session reset, empty-response handling, caching, and application/audit logging. | Active |
| 2026-08-18 | Locked the technical stack: Python, FastAPI, SQLite via raw `sqlite3`, Streamlit (HTTP client of FastAPI), LangGraph with a SQLite-backed checkpointer, JWT auth, `requirements.txt`, and Alembic for schema management. | Active |
| 2026-08-18 | Added business features, data model, API specification, backend module layout, non-functional/structural requirements, technical constraints, and UI screens with CSS/HTML styling; clarified the deterministic-core-first, agentic-flow-wraps-it architecture principle. | Active |