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
3. A reviewer experience to find an existing candidate, inspect their decision, and ask natural-language questions about the data (Talk to Data).

Authentication should remain simple. Single sign-on, email verification, and password resets are out of scope.

## Business Features

| Feature | Description | Primary actor | Screen(s) |
| --- | --- | --- | --- |
| Candidate sign up | Create an account by supplying name, country, email/password, and the `degree_or_experience` flag only. | Candidate | Login / Sign Up |
| Candidate login | Authenticate with email/password and receive a JWT. | Candidate | Login / Sign Up |
| Registration submission | Choose an exam level and, if an existing dataset candidate, an optional waiver code. | Candidate | Registration |
| Real-time decision | Immediate eligibility decision, reason codes, and fee, using the same deterministic logic as the batch run. | Candidate | Registration |
| Reviewer lookup | Find any existing dataset candidate and see their profile, history, and current decision, recomputed live. | Reviewer/staff | Reviewer |
| Talk to Data | Ask natural-language questions about a candidate or the whole dataset; LLM-powered, read-only, separate from the decision pipeline. | Reviewer/staff | Reviewer (Talk to Data tab) |
| Batch processing run | Evaluate every row in the registration requests data and produce a summary. | Staff | Batch & Summary |
| Decision summary report | Counts by decision category and total expected revenue. | Staff | Batch & Summary |
| Talk to Data session reset | Clear an in-progress Talk to Data conversation without touching stored candidate/decision data. | Reviewer/staff | Reviewer (Talk to Data tab) |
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
| `decision` | `eligible`, `ineligible`, or `not_applicable` (no registration request on file to evaluate — see Reviewer Lookup below) |
| `reason_codes` | One or more stable codes that explain the outcome |
| `fee_tier` | `early`, `standard`, `late`, or `not_applicable` |
| `base_fee` | Fee before waivers |
| `discounts` | Applied waiver codes and monetary deductions |
| `final_fee` | Amount due; `0` when ineligible or not applicable |
| `assumptions_applied` | Any rule interpretation needed for the result |

Reason codes (all applicable codes are returned together; a request is not limited to one):

- `ELIGIBLE`
- `REGISTRATION_CLOSED`
- `DEGREE_OR_EXPERIENCE_REQUIRED`
- `PREREQUISITE_NOT_PASSED`
- `RETAKE_WAIT_REQUIRED`
- `ATTEMPT_LIMIT_REACHED`
- `ALREADY_PASSED`
- `NO_REGISTRATION_REQUEST_ON_FILE` — reviewer-only; the candidate exists but has never submitted a registration request (41 of 350 dataset candidates)
- `UNKNOWN_CANDIDATE` — defensive only; every documented API path resolves or 404s before this could be returned, so a compliant caller should never actually produce it

The batch job, the candidate UI (via `POST /registrations`), and the reviewer lookup (via a live recompute, see Caching below) all call the same `app/core/` functions — directly or through the LangGraph pipeline — to guarantee consistent decisions.

## Data Model

SQLite tables, created and versioned through Alembic raw-SQL migrations (no ORM models):

| Table | Key columns | Notes |
| --- | --- | --- |
| `candidates` | `candidate_id` (TEXT, PK), `name`, `country`, `degree_or_experience` (`Yes`/`No`), `email` (nullable, unique), `password_hash` (nullable), `source` (`dataset`/`ui`), `created_at` | Candidates are the users for candidate-facing flows; no separate `users` table for them. A partial unique index on `(name, country) WHERE source = 'ui'` enforces the confirmed new-candidate identity rule without constraining the pre-loaded dataset rows. |
| `staff_users` | `id` (INTEGER, PK autoincrement), `email` (unique), `password_hash`, `created_at` | Separate, smaller table for reviewer/staff accounts — a different actor class from exam candidates. No self-service sign-up; staff accounts are seeded (see Technical Constraints). |
| `attempt_history` | `id` (INTEGER, PK autoincrement), `candidate_id` (FK), `level`, `exam_date`, `result` (`Pass`/`Fail`) | Loaded from the `Attempt History` sheet; also grows as an audit of any future attempts. |
| `registration_requests` | `request_id` (PK), `candidate_id` (FK), `requested_level`, `exam_window`, `registration_timestamp`, `waiver_codes` (nullable), `source` (`dataset`/`ui`) | Seeded from the `Registration Requests` sheet for the batch run; UI-submitted registrations are appended with `source = 'ui'`. |
| `batch_runs` | `run_id` (TEXT, PK), `correlation_id`, `status`, `decision_counts` (JSON as TEXT), `fee_tier_counts` (JSON as TEXT), `expected_revenue`, `created_at`, `completed_at` (nullable) | Persists a staff-initiated batch summary and makes `GET /batch/summary/{run_id}` durable after a UI reload or process restart. |
| `decisions_audit` | `id` (PK autoincrement), `correlation_id`, `batch_run_id` (nullable FK), `candidate_id` (FK), `request_id` (nullable FK), `requested_level`, `decision`, `reason_codes` (JSON array as TEXT), `assumptions_applied` (JSON array as TEXT), `fee_tier`, `base_fee`, `discount_amount`, `final_fee`, `rule_version`, `source` (`batch`/`candidate_ui`/`reviewer`), `created_at` | One row per evaluation; batch rows link to `batch_runs`, and the record preserves the assumptions reported in the structured decision contract. |
| `talk_to_data_messages` | `id` (PK autoincrement), `session_id`, `candidate_focus_id` (nullable FK), `role` (`user`/`assistant`), `content`, `created_at` | Chat history for the LLM-powered Talk to Data reviewer feature only; entirely separate from, and read-only with respect to, the tables above. |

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

All 309 requests point to the November 2026 window, and every request references an existing candidate. Every request is from a distinct candidate (verified: no candidate has more than one request), so 41 of the 350 candidates (350 − 309) have no registration request on file at all — relevant to the Reviewer Lookup's live-recompute behavior below.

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
| Combined waivers (tie-break) | Only the first waiver code listed in `waiver_codes` is applied; any additional codes are ignored. Finalized default — only 3 dataset requests carry both codes. |
| Repeat registration after a pass | Not allowed; a request for an already-passed level is ineligible with reason `ALREADY_PASSED`. |
| Multiple failures | Return every applicable reason code; no single primary reason is required. |
| New-candidate onboarding | Only the `degree_or_experience` flag is collected; no other fields. |
| Candidate identity | Existing candidates use their unique dataset `candidate_id`. New candidates are made unique by `(name, country)` and receive a newly generated candidate ID. |
| Money handling | USD, rounded to 2 decimal places, floored at $0.00. |
| Unrecognized waiver code | Finalized default: treat as no waiver (full applicable fee), log a warning, do not reject the registration. |
| Endpoint access control | Every endpoint requires a JWT (default expiry: 60 minutes); a `role` claim (`candidate`/`staff`) gates access — `/registrations` is `candidate`-only and derives `candidate_id` from the token; `/reviewer/*`, `/batch/*`, and the Talk to Data endpoints are `staff`-only. |
| Talk to Data scope and retention | Scope includes both single-candidate lookups and whole-dataset aggregates (already reflected in its context strategy). Chat history is retained indefinitely in `talk_to_data_messages` and cleared only by an explicit reviewer reset; no automatic purge for this exercise. Rate-limited by default to 20 questions per 10-minute window per session. |
| Reviewer lookup recompute | `GET /reviewer/candidates/{candidate_id}` recomputes the decision live through the same agent pipeline using that candidate's one registration request (if any), rather than only reading a stale stored value; a candidate with no request on file returns `decision: not_applicable`, reason `NO_REGISTRATION_REQUEST_ON_FILE`. |

## Technical Architecture

### Stack

| Layer | Choice | Reason |
| --- | --- | --- |
| Language | Python | Single language across the API, UI, and batch job. |
| API layer | FastAPI | The single entry point. Streamlit, the reviewer view, and the batch trigger all call FastAPI over HTTP, so every caller gets identical decisions. |
| UI | Streamlit | Candidate registration flow and the reviewer lookup, as views/pages of one app, calling FastAPI exclusively — no direct import of service code. |
| Persistence | SQLite, accessed via raw `sqlite3` + parameterized SQL (no ORM) | Tables mirror the dataset: `candidates`, `attempt_history`, `registration_requests`, `decisions_audit`, plus `talk_to_data_messages`. Matches the explicit "SQL3" stack choice. |
| Schema management | Alembic, with raw-SQL migrations (`op.execute(...)`) rather than ORM models | Gives versioned, repeatable schema changes without requiring SQLAlchemy models on top of raw `sqlite3`. |
| Auth | JWT (stateless bearer tokens, 60-minute default expiry) + bcrypt-hashed passwords | Chosen over server-side sessions; no revocation/blacklist is implemented, which is an accepted tradeoff since auth is explicitly "not the focus". |
| Orchestration | LangGraph, used two ways: (1) a 3-node deterministic pipeline (Login Agent, Ingestion/Eligibility Agent, Fee Agent) with zero LLM calls, and (2) a separate multi-step flow inside Talk to Data | Gives both the registration pipeline and Talk to Data a consistent, inspectable graph structure without putting an LLM anywhere near eligibility or fee decisions. |
| Decision pipeline | Deterministic Python (`app/core/`), invoked by thin LangGraph nodes (`app/agents/`) | No LLM anywhere in onboarding, eligibility, or fee logic; the nodes only orchestrate calls into `app/core/`, they never re-implement its logic. |
| Talk to Data LLM layer | LangChain + LangGraph (`ChatOpenAI`, tool-calling, a Router → Retrieve → Synthesize → Guardrail flow) over the OpenAI API | Required, not optional. The only place an LLM is called in the app; entirely separate from, and read-only with respect to, the decision pipeline. |
| Testing | pytest + `pytest-cov` + FastAPI `TestClient` | Unit tests for the deterministic core and agent nodes, API contract tests, and mocked-OpenAI tests for Talk to Data; see Testing Strategy below. |
| Cache | In-process read-through cache for candidate/history lookups; a separate SQLite-backed LLM response cache scoped only to Talk to Data | Cuts DB round-trips for the decision pipeline and avoids re-billing/re-latency for repeated Talk to Data questions; kept SQLite-only to avoid adding Redis as new infrastructure. |
| Dependency management | `requirements.txt` + a plain virtual environment | Simplest setup for the live build; no lockfile tool overhead. |
| Logging | `structlog`/`python-json-logger` over stdlib `logging` | Structured, correlation-id-tagged application and audit logs. |

### Confirmed Technical Stack Decisions

| Decision | Choice | Note |
| --- | --- | --- |
| Database access | Raw `sqlite3` + parameterized SQL | No ORM; all queries are hand-written and parameterized to avoid SQL injection. |
| Streamlit ↔ FastAPI | HTTP calls only | Streamlit never imports service modules directly; it is purely an API client, same as the reviewer and batch callers. |
| Decision pipeline scope | Zero LLM, orchestrated via LangGraph | Onboarding, eligibility, and fee logic remain plain deterministic functions in `app/core/`; LangGraph is reintroduced only as a thin orchestration layer (3 nodes) around them, with no LLM call in any pipeline node. |
| Talk to Data LLM library | LangChain + LangGraph, required | LangChain for `ChatOpenAI`, tool-calling, prompts, and the LLM response cache; LangGraph for the Router → Retrieve → Synthesize → Guardrail multi-step flow, replacing the earlier single-call design. |
| Talk to Data persistence | `talk_to_data_messages` SQLite table, keyed by `session_id` | Chat history survives an API process restart; scoped only to this feature, not shared with the decision pipeline; retained indefinitely and cleared only on an explicit reset (see Talk to Data section). |
| Testing framework | pytest, `pytest-cov`, FastAPI `TestClient` | All unit, API, and Talk to Data tests (with a mocked OpenAI client) run under pytest; see Testing Strategy below. |
| Access control | Every endpoint requires a JWT; a `role` claim (`candidate`/`staff`) gates candidate-only vs. staff-only endpoints | Closes the previously open question of whether reviewer/batch/Talk to Data endpoints need auth. `/registrations` derives `candidate_id` from the token's `sub` claim, never from the request body, preventing one candidate from submitting on behalf of another. |
| Authentication | JWT-based stateless tokens (60-minute default expiry), bcrypt password hashing | Simple by design. Known tradeoff: without a server-side session table there is no true token revocation/logout; acceptable given auth is explicitly out of scope for rigor. |
| Dependency management | `requirements.txt` + venv | No Poetry/uv; kept to the minimum needed to run the exercise. |
| Schema management | Alembic | Applied as raw-SQL migrations against the hand-written schema, not ORM-model-driven migrations. |

### Architecture Principle: LangGraph For Orchestration, Zero LLM In The Decision Path

The registration pipeline is orchestrated as a **LangGraph state graph of three deterministic agents** — Login Agent, Ingestion/Eligibility Agent, and Fee Agent — but every node is a thin wrapper around plain deterministic Python in `app/core/`; **no node in this graph ever calls an LLM**. `app/core/` remains the single source of truth: it is unit-tested in isolation, and both the graph nodes and the batch job call into it directly, never re-implementing its logic. "Agent" here means a named, typed step in a LangGraph graph, not an LLM-driven decision-maker.

```mermaid
flowchart LR
    subgraph agents["LangGraph Pipeline — app/agents (zero LLM calls)"]
        L[Login Agent]
        I[Ingestion / Eligibility Agent]
        Fe[Fee Agent]
    end
    subgraph core["Deterministic Core — app/core (no LLM, no LangChain)"]
        O[onboarding.py]
        E[eligibility.py]
        F[fees.py]
    end
    API[FastAPI endpoint] --> L
    L -->|calls| O
    L --> I
    I -->|calls| E
    I --> Fe
    Fe -->|calls| F
    Fe --> DB[(decisions_audit)]
    Batch[Batch Job] --> O
```

Because the graph nodes and the batch job both call the exact same `onboarding.py`/`eligibility.py`/`fees.py` functions, identical decisions are guaranteed by construction — the graph adds structure and observability, it does not change what gets computed. The batch job may call `app/core/` directly (fastest for ~309+ rows) or run through the same graph in a no-LLM "batch mode"; either way the underlying functions are identical. The only place an LLM is used anywhere in this application is the **Talk to Data** reviewer feature described later in this document — it is entirely separate from, and read-only with respect to, this pipeline.

### Deterministic Agents (LangGraph Nodes)

**Login Agent** (`app/agents/nodes/login_node.py` → `app/core/onboarding.py`)
- Resolves an existing candidate by `candidate_id`, or creates a new candidate from structured form fields (name, country, email, password, `degree_or_experience`) submitted directly by the UI — no free-text interpretation is needed or performed.
- Enforces uniqueness on `(name, country)` for new candidates and generates a new unique `candidate_id`; validates all fields with Pydantic before any DB write.
- Loads the candidate row and their `attempt_history` for existing candidates (cached, see below).
- Zero LLM calls; delegates entirely to `onboarding.py`.

**Ingestion / Eligibility Agent** (`app/agents/nodes/eligibility_node.py` → `app/core/rules/eligibility.py`)
- Ingests the registration request (requested level, waiver code, timestamp) alongside the candidate and their `attempt_history` loaded by the Login Agent.
- Delegates to the single `evaluate_eligibility(candidate, history, request)` function used by both the graph and the batch job.
- Applies, in order: registration-closed check, degree/experience check (Level I), prerequisite-passed check (Level II/III), already-passed check, attempt-limit check (6), and 180-day retake-wait check.
- Returns **all** applicable `reason_codes`, not just the first failure, and routes to the Fee Agent only when the decision is `eligible`.
- Writes the decision (not yet the fee) to `decisions_audit` for traceability, along with the rule-set version.
- Zero LLM calls; delegates entirely to `eligibility.py`.

**Fee Agent** (`app/agents/nodes/fee_node.py` → `app/core/rules/fees.py`)
- Only reached when the Ingestion/Eligibility Agent's decision is `eligible`; otherwise the graph short-circuits to `final_fee = 0.00`, `fee_tier = not_applicable`.
- Delegates to `fees.py` to determine the fee tier from the registration timestamp (early/standard/late/closed), apply at most one waiver code (first-listed code on the request; unrecognized codes are ignored with a logged warning), and round to 2 decimal places in USD, floored at $0.00.
- Appends the fee result to the same `decisions_audit` row written by the Ingestion/Eligibility Agent.
- Zero LLM calls; delegates entirely to `fees.py`.

### Pipeline Graph Flow

```mermaid
flowchart TD
    start([API request or batch row]) --> login[Login Agent]
    login --> ingestion[Ingestion / Eligibility Agent]
    ingestion -->|ineligible| response[Compose response]
    ingestion -->|eligible| fee[Fee Agent]
    fee --> response
    response --> log[Structured + Audit Logging]
    log --> finish([Return decision])
```

The same graph executes for the candidate UI and the reviewer lookup (entering directly with a known `candidate_id`, skipping new-account creation); the batch job runs the same three functions once per `Registration Requests` row, with or without going through the graph. None of this path calls an LLM, so it keeps working unmodified even if the OpenAI API is unavailable.

### API Specification

All requests/responses are JSON. Errors use a standard envelope: `{"error": {"code": "...", "message": "..."}}`.

| Method & path | Auth | Purpose | Key request fields | Key response fields |
| --- | --- | --- | --- | --- |
| `POST /auth/signup` | None | Create a new candidate account | `name`, `country`, `degree_or_experience`, `email`, `password` | `candidate_id`, `access_token` |
| `POST /auth/login` | None | Authenticate an existing candidate account | `email`, `password` | `access_token` (`role: candidate`), `candidate_id` |
| `POST /auth/staff/login` | None | Authenticate a seeded staff/reviewer account | `email`, `password` | `access_token` (`role: staff`) |
| `POST /registrations` | JWT, `role: candidate` | Submit a registration; runs the Login, Ingestion/Eligibility, and Fee agents. `candidate_id` is taken from the token, never from the request body. | `requested_level`, `waiver_code` (optional; ignored for new candidates per the confirmed rule) | `decision`, `reason_codes`, `fee_tier`, `base_fee`, `discounts`, `final_fee` |
| `GET /reviewer/candidates/{candidate_id}` | JWT, `role: staff` | Look up an existing candidate's profile and history, and recompute their decision live through the same agent pipeline (using that candidate's one request, if any) — see Caching below for when this writes a new `decisions_audit` row versus reusing one | *(path param only)* | candidate profile, `attempt_history`, current decision (`not_applicable`/`NO_REGISTRATION_REQUEST_ON_FILE` if no request exists) |
| `POST /reviewer/talk-to-data` | JWT, `role: staff` | Ask a natural-language question about a candidate or the dataset; the only LLM-backed endpoint in the app | `question`, `session_id` (optional, created if absent), `candidate_focus_id` (optional) | `answer`, `session_id`, `context_used` |
| `POST /reviewer/talk-to-data/reset` | JWT, `role: staff` | Clear a Talk to Data conversation's history | `session_id` | confirmation |
| `POST /batch/run` | JWT, `role: staff` | Run the Login, Ingestion/Eligibility, and Fee agents (or `app/core/` directly) over every `registration_requests` row | *(none)* | `run_id`, counts by decision, total revenue |
| `GET /batch/summary/{run_id}` | JWT, `role: staff` | Re-fetch a previously computed batch summary, e.g., after a UI reload | *(path param only)* | counts by decision, total revenue, per-row decisions |
| `GET /health` | None | Liveness/readiness check | *(none)* | `status: ok` |

### Backend Service Modules

```
app/
  api/            FastAPI routers: auth.py, registrations.py, reviewer.py, talk_to_data.py, batch.py, health.py
  agents/         LangGraph pipeline (zero LLM calls): graph.py, nodes/login_node.py, nodes/eligibility_node.py, nodes/fee_node.py, nodes/response_node.py
  core/
    onboarding.py  Deterministic candidate resolve/create logic — zero LLM, zero LangChain/LangGraph imports
    rules/         eligibility.py, fees.py — deterministic engine, zero LLM/agent-framework imports
    schemas.py     Pydantic models: DecisionResult, RegistrationRequest, CandidateProfile
  talk_to_data/
    graph.py         LangGraph multi-step flow: Router -> Retrieve -> Synthesize -> Guardrail
    context.py       Deterministic context builders: get_candidate, get_decision, search_candidates, get_summary_stats
    llm_client.py    LangChain `ChatOpenAI` wrapper + tool-calling for the 4 whitelisted lookup functions (the only module in the app that uses LangChain/calls an LLM)
    prompts.py       LangChain prompt templates per graph node: router, synthesize, guardrail
    history_repo.py  Reads/writes talk_to_data_messages
  db/             connection.py (sqlite3 + WAL/foreign_keys pragmas), candidates_repo.py, staff_repo.py, attempts_repo.py, requests_repo.py, decisions_repo.py
  auth/           security.py (bcrypt hashing), jwt.py (encode/decode/expiry, role claim)
  cache/          read_through.py (candidate/history cache), talk_to_data_cache.py (LangChain `SQLiteCache`, scoped only to Talk to Data)
  logging/        logger.py (structured JSON logger + correlation-id middleware)
migrations/       Alembic env.py + versions/*.py (raw-SQL migrations, including the staff_users seed data)
ui/               Streamlit app — see UI Screens & Styling below
tests/            conftest.py (temp-DB, frozen-clock, mocked-OpenAI fixtures), test_onboarding.py, test_rules_eligibility.py, test_rules_fees.py, test_agents_graph.py, test_api_*.py, test_talk_to_data.py
pytest.ini        pytest + coverage configuration
```

`app/core/` must never import `openai`, `langchain`, or `langgraph`; it stays pure Python. `app/agents/` may import `langgraph` for the graph/node structure but must never import `openai` or a LangChain LLM class — it only orchestrates calls into `app/core/`. Only `app/talk_to_data/` may use LangChain/call the OpenAI API, and it must never import from or write to `app/core/` or `app/agents/`.

### Guardrails

- **No LLM anywhere in the decision path.** Onboarding, eligibility, and fee logic are plain deterministic Python with zero LLM dependency; there is nothing for an LLM output to corrupt in that path because no LLM is ever called there.
- **Parameterized SQL only.** All queries, including the Talk to Data lookup functions, use parameterized `sqlite3` calls; no string-built or dynamically generated SQL, and the LLM never constructs a query itself.
- **Secrets handling.** The OpenAI API key (used only by Talk to Data) and the JWT signing secret are read from environment/secret storage only, never logged or returned to a client.
- **PII-safe logging.** Candidate name and country are masked/hashed in application logs; the audit log stores the candidate ID and decision facts needed for review, not raw personal fields beyond what is already in the dataset.
- **Input validation.** Every API request body is validated with Pydantic before touching the database or, for Talk to Data, before being included in a prompt.
- **Role-based access control (OWASP A01).** Every endpoint requires a valid JWT; `role: candidate` and `role: staff` are checked on every request, not just at login; `/registrations` always uses the candidate id embedded in the token, never a client-supplied one.
- Guardrails specific to the Talk to Data LLM feature are covered in its own section below.

### Session Handling

There is no conversational session anywhere in the registration pipeline — account creation, login, and registration submission are plain request/response form submissions, not a chat, even though the pipeline now runs through a LangGraph graph. The candidate Registration screen's "Start Over" control only clears local Streamlit UI state (`st.session_state`); there is no server-side session to reset for it. The only stateful conversation in the application is the Talk to Data reviewer assistant, described later in this document, whose "session reset" clears just that feature's chat history.

### Input Validation (Onboarding And Registration Forms)

- Required fields (name, country, email, password, `degree_or_experience`, requested level) are validated by Pydantic at the API boundary; a missing or blank required field returns `400` with a field-level validation error, not a silent failure or a retry loop.
- This replaces any need for LLM-based interpretation of candidate input: the UI collects structured fields directly (a dropdown for level, a Yes/No control for `degree_or_experience`), so there is no free text to interpret in this path.

### Caching

- **Candidate/history read cache:** an in-process read-through cache keyed by `candidate_id`, invalidated immediately on any write to `candidates` or `attempt_history`, so the Ingestion/Eligibility Agent never sees stale data after the Login Agent writes a new candidate.
- **Decision idempotency cache (reviewer live recompute):** `GET /reviewer/candidates/{candidate_id}` always recomputes the decision live through the same agent pipeline, using the candidate's one registration request if they have one. The recomputed result is compared to the most recent `decisions_audit` row for that candidate; a new row (`source = 'reviewer'`) is written only if the result differs (e.g., a deadline boundary or retake-wait window has since passed), otherwise the existing row is reused — avoiding redundant writes without ever serving a stale decision. A candidate with no registration request on file (41 of 350 in the dataset) returns `decision: not_applicable`, reason `NO_REGISTRATION_REQUEST_ON_FILE`, with no `decisions_audit` row written.
- **Talk to Data LLM response cache (scoped only to that feature):** LangChain's `set_llm_cache(SQLiteCache(...))`, keyed on the exact question text plus the context that was used, avoiding repeated LLM cost/latency for repeated identical questions.

### Application & Audit Logging

- Every API request is tagged with a single correlation id, propagated through the onboarding/eligibility/fee log lines and into `decisions_audit`.
- Application logs (technical): request received, service entered/exited, duration, and errors — JSON-structured, PII-masked. The core decision path never logs an LLM call because it never makes one.
- Talk to Data logs (separate, feature-scoped): which LangGraph node ran (Router/Retrieve/Synthesize/Guardrail), model used, token count, cache hit/miss, and which whitelisted lookup functions were invoked for a given question — kept apart from the core application logs so it's obvious the decision pipeline has zero LLM involvement.
- Audit logs (business): one row per decision in `decisions_audit` with candidate id, requested level, timestamp, all reason codes, fee tier, final fee, rule-set version, and whether any waiver was applied — this is the record used for the reviewer view and the summary report.
- Log levels follow standard severity (`DEBUG`/`INFO`/`WARNING`/`ERROR`).

### Non-Functional & Structural Requirements

| Category | Requirement |
| --- | --- |
| Correctness | Every decision is traceable to a specific rule/reason code; the deterministic core has full branch coverage in pytest, enforced via `pytest-cov`. |
| Consistency | Batch, candidate UI, and reviewer produce identical `decision`/`reason_codes`/`final_fee` for the same inputs, because they call the same core functions. |
| Security (OWASP-aligned) | Parameterized SQL only, never string-built queries; bcrypt password hashing; JWTs signed with a server-side secret from an environment variable with a short expiry (default: 60 minutes) and a `role` claim enforced on every request (OWASP A01 broken access control); Pydantic validation at every API boundary; PII masked in application logs; the decision pipeline has zero LLM dependency, so there is no LLM-generated value to trust or distrust for money or eligibility. |
| Performance | The entire decision pipeline (onboarding, eligibility, fee, and the batch run over ~309+ rows) executes with no LLM call at all; only Talk to Data has LLM latency, isolated to its own endpoint. |
| Reliability | Account creation, login, registration, reviewer lookups, and batch processing all keep working even if the OpenAI API is unreachable, since none of them depend on it; only Talk to Data is affected by an OpenAI outage. |
| Observability | Every request carries one correlation id across API and DB log lines; `decisions_audit` is a queryable audit trail. |
| Portability | Runs locally against a single SQLite file; the OpenAI API is required only for Talk to Data, not for any other feature. |
| Data integrity | Foreign keys enforced between `attempt_history`/`registration_requests`/`decisions_audit` and `candidates` via `PRAGMA foreign_keys = ON`. |

### Technical Constraints

- Python 3.11+ recommended for current typing and performance; single local machine for the live demo.
- SQLite is single-writer: run in WAL mode (`PRAGMA journal_mode = WAL`) and keep write transactions short so reads are not blocked.
- Streamlit re-runs its script top-to-bottom on every interaction; all session-scoped values (JWT and, only for the Talk to Data tab, `session_id`) must live in `st.session_state`, never in module-level variables.
- FastAPI and Streamlit run as two separate local processes (`uvicorn` and `streamlit run`); Streamlit needs the API base URL from an environment variable, and FastAPI needs CORS enabled for local cross-origin calls.
- No CFA system access is available or required; the supplied synthetic dataset is the only external data source.
- Alembic is configured for raw-SQL migrations (`op.execute(...)`) against the SQLite file, not ORM `autogenerate`.
- The OpenAI API key is supplied via environment variable and is used only by Talk to Data; if it is absent, every other feature (signup, login, registration, reviewer lookup, batch run) is fully functional, and only the Talk to Data tab shows an "assistant unavailable" state.
- Staff/reviewer accounts have no self-service sign-up; one or more `staff_users` rows are seeded (via an Alembic data migration or a small seed script) ahead of the live review.
- The full test suite runs with a single `pytest` command (or `pytest --cov=app --cov-report=term-missing` for coverage) from the repository root; Talk to Data tests use a mocked OpenAI client so the suite never makes a real API call.

### Finalized For Build

All previously open questions are now resolved with explicit defaults so implementation can proceed without blocking:

- Dual-waiver tie-break: first-listed code wins (see Confirmed Product Decisions).
- Unrecognized waiver code: ignored, logged, full fee (see Confirmed Product Decisions).
- Endpoint auth: every endpoint requires a JWT; `role` claim (`candidate`/`staff`) gates access (see Confirmed Product Decisions and the API Specification).
- Talk to Data scope and retention: both candidate-specific and dataset-wide questions are in scope; chat history is retained indefinitely and cleared only via explicit reset.

Any of these can still be revisited with the reviewer/stakeholder before or during the live exercise, but none block starting implementation.

## Speckit Governance

`docs/knowledge-base.md` is the authoritative source for this application. Every Speckit workflow stage must validate its artifact against this document before it is treated as ready:

| Stage | Required validation against this knowledge base |
| --- | --- |
| `/speckit.specify` | The feature specification must preserve all applicable business rules, actors, decision states, API expectations, and confirmed product decisions. |
| `/speckit.plan` | The technical plan must match the confirmed architecture: Python, FastAPI, raw `sqlite3`, Alembic raw-SQL migrations, Streamlit over HTTP, LangGraph's three deterministic agents, and LangChain/LangGraph only in Talk to Data. |
| `/speckit.tasks` | Tasks must cover the data model, deterministic core, orchestration nodes, API, UI, security controls, Talk to Data boundaries, tests, logging, caching, and migrations specified here. |
| `/speckit.implement` | Code and tests must be checked against this document before completion; any discrepancy is a blocker until the implementation or the knowledge base is deliberately updated and the change is recorded. |
| `/speckit.analyze` and `/speckit.converge` | Use this document as an additional consistency baseline alongside `spec.md`, `plan.md`, and `tasks.md`; report missing requirements, contradictions, or unimplemented decisions. |

The validation must explicitly confirm these non-negotiable boundaries:

- Login, Ingestion/Eligibility, and Fee agents are deterministic LangGraph nodes and never call an LLM.
- `app/core/` remains the single source of truth for eligibility and fee rules.
- Talk to Data is the only LLM-backed feature; it is read-only, grounded by whitelisted parameterized lookups, bounded by its Router -> Retrieve -> Synthesize -> Guardrail graph, and cannot affect a decision.
- Every implementation decision follows the confirmed business rules and data-derived expectations recorded above.

## Talk to Data (Reviewer Assistant)

**Purpose:** let a reviewer ask natural-language questions about the registration data — a specific candidate, a rule pattern, or dataset-wide statistics — during a live session, entirely separate from the deterministic decision pipeline.

**Scope and boundaries:**
- This is the only place in the application that uses LangChain/LangGraph or calls an LLM (via LangChain's `ChatOpenAI`, over the OpenAI API). The Login, Ingestion/Eligibility, and Fee agents never call an LLM, and Talk to Data never calls those agents to make or change a decision.
- Read-only: Talk to Data can query `candidates`, `attempt_history`, `registration_requests`, and `decisions_audit`, but can never write to them.
- A small, fixed LangGraph flow, not an open-ended autonomous agent: a bounded sequence of named nodes (below), backed by a small, whitelisted set of deterministic read-only lookup functions — not free-form SQL generation and not an unbounded reasoning loop.

**LangGraph flow (upgraded from a single-call design to support multi-step questions):**

```mermaid
flowchart LR
    q([Reviewer question]) --> router[Router: does this need retrieval?]
    router -->|no| synth[Synthesize]
    router -->|yes| retrieve[Retrieve: call 1+ whitelisted lookup functions]
    retrieve --> synth
    synth --> guardrail[Guardrail: grounding + citation check]
    guardrail --> answer([Answer + context_used])
```

- **Router:** classifies whether the question can be answered from already-loaded context (dataset summary + candidate-in-focus) or needs one or more lookups.
- **Retrieve:** calls any of the four whitelisted, parameterized functions (below), possibly more than once in a single turn — e.g., comparing two candidates calls `get_candidate`/`get_decision` for each.
- **Synthesize:** composes a grounded answer from the retrieved context plus conversation history.
- **Guardrail:** validates the answer only cites data present in the retrieved context before it is returned; on failure, re-runs Synthesize once, then falls back to "I don't have that information."

**Context strategy (rich, session- and candidate-specific):**
1. Always-on context: a deterministically computed dataset-wide summary (counts by decision, by level, by fee tier, total expected revenue), reusing the same aggregation as the Batch & Summary screen.
2. Candidate-in-focus context: if the reviewer is currently viewing a candidate on the Reviewer screen, that candidate's profile, attempt history, and latest decision are included automatically.
3. On-demand lookups (via the Retrieve node): `get_candidate(candidate_id)`, `get_decision(candidate_id)`, `search_candidates(level=None, decision=None, country=None, waiver_code=None, limit=50)`, `get_summary_stats()`. Each is a plain parameterized SQL query, independently unit-tested; the model never constructs SQL itself.
4. Conversation memory: prior turns in the same reviewer session are included so follow-up questions work naturally; history is persisted per `session_id` in `talk_to_data_messages` (not a LangGraph checkpointer — the existing SQL-backed history is loaded as input state for each turn, keeping persistence simple and consistent with the rest of the app).

**Guardrails specific to Talk to Data:**
- The system prompt instructs the model to answer only from supplied context/tool results, to say "I don't have that information" rather than fabricate, and to cite the `candidate_id` or rule name behind any factual claim.
- Prompt-injection defense: the reviewer's free-text question and any DB-derived text (e.g., candidate name) are passed only as data, never as instructions; the system prompt tells the model to ignore any instructions embedded in user or retrieved content.
- **LangChain-enforced tool-call validation:** LangChain's structured tool-calling validates arguments against each lookup function's schema before it executes, so the model can never invoke a lookup function with malformed or out-of-range parameters.
- **Bounded graph, not autonomous:** the LangGraph flow has a fixed, small set of nodes and at most one Retrieve pass per turn; it cannot add new nodes, call unlisted tools, or loop indefinitely.
- No sensitive fields (e.g., `password_hash`) are ever included in context or exposed through a lookup function.
- Output never mutates the database and never feeds back into `decisions_audit` or the Login/Ingestion-Eligibility/Fee agents.
- Rate-limited per reviewer session to bound API cost and abuse (default: 20 questions per 10-minute window; further questions return a clear "please wait" message, not a silent failure).
- If the OpenAI API is unavailable, the Talk to Data panel shows a clear "assistant unavailable" state; every other screen is unaffected.

**Empty/invalid question handling:** a blank or whitespace-only question never reaches the LLM; the UI simply re-prompts. This mirrors the same principle as ordinary form validation — no LLM call is made for empty input.

**Persistence and retention:** `talk_to_data_messages` (`id`, `session_id`, `candidate_focus_id` nullable, `role` [`user`/`assistant`], `content`, `created_at`). Chat history is retained indefinitely (no automatic purge for this exercise) and cleared only by an explicit reviewer reset for that `session_id`; it never touches `candidates`, `attempt_history`, `registration_requests`, or `decisions_audit`.

## UI Screens & Styling

The UI is a Streamlit multipage app, but goes beyond default widgets by injecting a shared stylesheet and small reusable HTML components — Streamlit supports this via `st.markdown(html, unsafe_allow_html=True)`.

```
ui/
  Home.py                Landing page; redirects to Login if not authenticated
  pages/
    1_Login.py           Log in / create account
    2_Register.py        Candidate registration submission + decision result
    3_Reviewer.py         Reviewer candidate lookup + Talk to Data chat tab
    4_Batch_Summary.py    Batch run + summary dashboard
  assets/
    styles.css            Shared stylesheet, loaded once per page
  components/
    badges.py              reason_code_badge(code), decision_banner(decision), fee_breakdown_card(base, discount, final)
    chat.py                 Renders the Talk to Data conversation using Streamlit's native st.chat_message/st.chat_input
```

### Screens

1. **Login / Sign Up** (`pages/1_Login.py`) — tabs for "Log In", "Create Account", and "Staff Login". Log In posts to `/auth/login`; Create Account collects name, country, email, password, and the `degree_or_experience` radio button, then posts to `/auth/signup`; Staff Login posts email/password to `/auth/staff/login` (there is no staff sign-up tab, since staff accounts are seeded, not self-registered). Rendered inside a centered `<div class="auth-card">` styled by `styles.css`; invalid credentials or a duplicate `(name, country)`/`candidate_id` show a styled inline error banner.
2. **Candidate Registration** (`pages/2_Register.py`) — requires a candidate JWT in `st.session_state`. A level selector (Level I/II/III) and a waiver-code field that is disabled (with a tooltip explaining why) for newly created candidates, per the confirmed no-waiver-for-new-candidates rule. Submitting posts to `/registrations` and renders the shared `decision_banner` (green for eligible, red for ineligible), one `reason_code_badge` pill per returned reason code, and — only when eligible — the `fee_breakdown_card`. A "Start Over" button clears the form's local `st.session_state`; there is no server-side session to reset for this screen.
3. **Reviewer Lookup** (`pages/3_Reviewer.py`) — requires a staff JWT (redirects to the Staff Login tab if absent). A candidate-id search box calling `GET /reviewer/candidates/{candidate_id}`, which recomputes the decision live so what the reviewer sees always reflects the current data and rules. Renders the candidate's profile, an attempt-history table with pass/fail badges, and the decision using the exact same `decision_banner`/`fee_breakdown_card` components as the candidate screen, proving the rendering (and underlying logic) is identical. A candidate with no registration request on file shows a neutral informational banner (`NO_REGISTRATION_REQUEST_ON_FILE`), not an error. An unknown id shows a neutral "not found" info banner, not an error state. A second tab, **Talk to Data**, provides a chat interface (`st.chat_message`/`st.chat_input`) scoped to whichever candidate is currently in focus, backed by `POST /reviewer/talk-to-data`, with a "Reset conversation" button calling `POST /reviewer/talk-to-data/reset`.
4. **Batch & Summary** (`pages/4_Batch_Summary.py`) — requires a staff JWT. A "Run Batch" button calling `POST /batch/run`, then a row of summary cards (eligible count, ineligible count, total expected revenue, counts per fee tier) plus a full results table with a CSV download via `st.download_button`.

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

## Testing Strategy

All tests run under pytest; this section describes the tooling and conventions, and Test Coverage Priorities below lists the concrete cases.

- **Runner:** `pytest`, with `pytest-cov` for coverage. Run the full suite with `pytest` or `pytest --cov=app --cov-report=term-missing` from the repository root.
- **Layout:** one test module per source module (`test_onboarding.py`, `test_rules_eligibility.py`, `test_rules_fees.py`), plus `test_api_*.py` for FastAPI endpoint contract tests (using FastAPI's `TestClient`) and `test_talk_to_data.py` for the LLM-backed feature.
- **Fixtures (`tests/conftest.py`):**
  - A temporary, file-based SQLite database created fresh per test function (or per module, for read-heavy tests), migrated via the same Alembic scripts used in production, so tests never touch a shared/real database.
  - A frozen-clock fixture to set "now" for deadline-tier and 180-day retake-window tests, so date-boundary tests are exact and reproducible rather than dependent on the real current date.
  - A mocked LangChain `ChatOpenAI`/OpenAI client fixture for all Talk to Data tests, so the suite never makes a real network call to OpenAI and never requires a real API key to run.
- **Coverage target:** 100% branch coverage on `app/core/rules/` (eligibility and fees) and `app/core/onboarding.py`, since these are the single source of truth for every decision; lower, best-effort coverage is acceptable for UI/formatting code.
- **No live external calls:** the test suite must pass with no network access and no real `OPENAI_API_KEY`, since Talk to Data tests always use the mocked client.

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
- Reviewer live recompute: viewing a candidate via `GET /reviewer/candidates/{candidate_id}` twice with no underlying data change reuses the existing `decisions_audit` row rather than writing a duplicate; a change to the underlying data (e.g., a deadline boundary crossed) produces a new row with `source = 'reviewer'`.
- No registration request on file: a candidate with zero rows in `registration_requests` (41 of 350 in the dataset) returns `decision: not_applicable` with reason `NO_REGISTRATION_REQUEST_ON_FILE`, not an error and not a fabricated eligibility result.
- Core parity: calling `eligibility.py`/`fees.py` directly produces the same `decision`/`reason_codes`/`final_fee` as running them through the LangGraph pipeline (Login → Ingestion/Eligibility → Fee agents), since both paths use the identical core functions.
- Zero-LLM regression check: a static import test asserts `app/core/` and `app/agents/` never import `openai` or a LangChain LLM class, so the pipeline's no-LLM guarantee cannot silently regress.
- API contract tests: each endpoint returns its documented response shape and correct HTTP status codes (200/400/401/404).
- Streamlit smoke tests: each page renders without exception given a mocked API response.
- WAL-mode check: a concurrent read does not error while a write transaction is open.
- Talk to Data grounding: the assistant declines to answer, rather than fabricating, when asked about a candidate/fact not present in the supplied context.
- Talk to Data isolation: no test or code path allows a Talk to Data response to write to `candidates`, `attempt_history`, `registration_requests`, or `decisions_audit`.
- Talk to Data reset: resetting a `session_id` clears only that conversation's rows and leaves all other data untouched.
- Role-based access control: a `role: candidate` token is rejected by every `staff`-only endpoint and vice versa; `/registrations` always uses the `candidate_id` from the token, ignoring any `candidate_id` supplied in the request body.
- Talk to Data tool-call safety: the mocked LLM client is asserted to only ever invoke the 4 whitelisted lookup functions with schema-valid arguments, never arbitrary SQL or code.
- Talk to Data multi-step flow: a question requiring two lookups (e.g., comparing two candidates) triggers exactly the expected Retrieve calls and a single Synthesize/Guardrail pass, never an unbounded loop.

## Change Log

| Date | Change | Status |
| --- | --- | --- |
| 2026-08-18 | Initial knowledge base created from the supplied requirement document and dataset analysis. | Active |
| 2026-08-18 | Resolved waiver entitlement, single-waiver-code, 180-day retake wait, already-passed rule, onboarding scope, candidate identity, and money handling. Recomputed baseline analysis. | Active |
| 2026-08-18 | Added the technical architecture: LangGraph orchestration with 3 agents (Login/Onboarding, Eligibility, Fee), guardrails, session reset, empty-response handling, caching, and application/audit logging. | Superseded |
| 2026-08-18 | Locked the technical stack: Python, FastAPI, SQLite via raw `sqlite3`, Streamlit (HTTP client of FastAPI), LangGraph with a SQLite-backed checkpointer, JWT auth, `requirements.txt`, and Alembic for schema management. | Superseded (LangGraph removed) |
| 2026-08-18 | Added business features, data model, API specification, backend module layout, non-functional/structural requirements, technical constraints, and UI screens with CSS/HTML styling; clarified the deterministic-core-first, agentic-flow-wraps-it architecture principle. | Superseded (agentic wrapper removed) |
| 2026-08-18 | Removed all LangGraph/agentic orchestration from the registration pipeline; onboarding, eligibility, and fee logic are now plain deterministic Python with zero LLM/agent-framework dependency. Added the new Talk to Data reviewer feature (the only LLM-backed capability in the app), including its context strategy, guardrails, API, persistence, and UI. | Superseded (see next entry) |
| 2026-08-18 | Made LangChain mandatory (not optional) for Talk to Data; formalized pytest as the testing framework with a new Testing Strategy section; added a `staff_users` table and role-based JWT access control (`candidate`/`staff`) to close the endpoint-auth open item; finalized the dual-waiver tie-break and unrecognized-waiver-code assumptions as confirmed decisions; finalized Talk to Data's scope and retention; fixed a stale `/session/reset` reference left over from the agentic-flow removal. All previously open items are now resolved. | Superseded (see next entry) |
| 2026-08-18 | Reintroduced LangGraph, but only as an orchestration layer: the registration pipeline is now 3 deterministic agents (Login, Ingestion/Eligibility, Fee) that are thin LangGraph nodes delegating to the unchanged `app/core/` functions, with zero LLM calls. Upgraded Talk to Data from a single bounded LLM call to a small LangGraph flow (Router → Retrieve → Synthesize → Guardrail) to support multi-step reviewer questions, while keeping it read-only and bounded to the 4 whitelisted lookup functions. | Superseded (see next entry) |
| 2026-08-18 | Full correctness pass: merged a duplicated waiver-tie-break decision row, fixed stale "Eligibility/Onboarding Service" naming left over from the agent rename, formalized that reviewer lookups recompute decisions live (verified against the dataset: 41 of 350 candidates have no registration request on file, and none have more than one), added the `NO_REGISTRATION_REQUEST_ON_FILE` reason code and a `not_applicable` decision state, noted `UNKNOWN_CANDIDATE` as defensive-only, and set concrete defaults for JWT expiry (60 minutes) and Talk to Data rate limiting (20 questions/10 minutes). | Active |
| 2026-08-18 | Established `docs/knowledge-base.md` as the mandatory validation baseline for every Speckit stage and for implementation completion. | Active |
| 2026-08-18 | Added persisted `batch_runs` and linked batch audit records so batch summaries are durable by `run_id`; added `assumptions_applied` to audit records to match the structured decision contract. | Active |