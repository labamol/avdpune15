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
| Tie-break when multiple waiver codes exist | Apply whichever code appears first in the `waiver_codes` field. | 3 dataset requests carry both `SCHOLAR25` and `PARTNER100`; confirm this ordering matches source-data intent. |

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