from __future__ import annotations

import io
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

from app.agents.graph import registration_graph
from app.core.schemas import Attempt, Decision, DecisionResult, FeeTier, RegistrationRequest
from app.db import attempts_repo, candidates_repo, requests_repo


def lookup_candidate(connection, candidate_id: str) -> dict | None:
    candidate = candidates_repo.get_candidate(connection, candidate_id)
    if candidate is None:
        return None
    canonical_id = candidate["candidate_id"]
    attempts = [
        Attempt(
            candidate_id=row["candidate_id"],
            level=row["level"],
            exam_date=datetime.fromisoformat(row["exam_date"]),
            result=row["result"],
        )
        for row in attempts_repo.get_attempts(connection, canonical_id)
    ]
    requests = requests_repo.get_requests_for_candidate(connection, canonical_id)
    registration_request = None
    if not requests:
        result = DecisionResult(
            decision=Decision.NOT_APPLICABLE,
            reason_codes=["NO_REGISTRATION_REQUEST_ON_FILE"],
            assumptions_applied=[],
            fee_tier=FeeTier.NOT_APPLICABLE,
            base_fee=Decimal("0.00"),
            final_fee=Decimal("0.00"),
        )
    else:
        row = requests[-1]
        try:
            reg_ts = datetime.fromisoformat(row["registration_timestamp"])
        except Exception:
            reg_ts = datetime.now(timezone.utc)
        request = RegistrationRequest(
            candidate_id=canonical_id,
            requested_level=row["requested_level"],
            registration_timestamp=reg_ts,
            waiver_code=row["waiver_codes"],
            request_id=row["request_id"],
            exam_window=row["exam_window"],
            source=row["source"],
        )
        registration_request = {
            "requested_level": request.requested_level.value,
            "exam_window": request.exam_window,
            "registration_timestamp": request.registration_timestamp.isoformat(),
            "waiver_code": request.waiver_code,
        }
        result = registration_graph.invoke({"candidate_row": candidate, "attempts": attempts, "request": request})["result"]

    return {
        "candidate": {
            "candidate_id": canonical_id,
            "name": candidate["name"],
            "country": candidate["country"],
            "degree_or_experience": candidate["degree_or_experience"] in ("Yes", True, 1),
            "source": candidate["source"],
            "created_at": candidate["created_at"],
        },
        "registration_request": registration_request,
        "attempt_history": [item.model_dump(mode="json") for item in attempts],
        "decision": result.model_dump(mode="json"),
    }


def get_all_records(connection) -> list[dict]:
    # Retrieve all candidates with their registration requests and attempt counts
    candidates = connection.execute("SELECT * FROM candidates ORDER BY candidate_id").fetchall()
    all_requests = {r["candidate_id"]: r for r in connection.execute("SELECT * FROM registration_requests").fetchall()}
    all_attempts = connection.execute("SELECT candidate_id, COUNT(*) as count, GROUP_CONCAT(level || ': ' || result, ', ') as history FROM attempt_history GROUP BY candidate_id").fetchall()
    attempts_map = {r["candidate_id"]: {"count": r["count"], "history": r["history"]} for r in all_attempts}

    records = []
    for cand in candidates:
        cid = cand["candidate_id"]
        req = all_requests.get(cid)
        att_info = attempts_map.get(cid, {"count": 0, "history": "None"})

        if req:
            try:
                reg_ts = datetime.fromisoformat(req["registration_timestamp"])
            except Exception:
                reg_ts = datetime.now(timezone.utc)

            raw_attempts = attempts_repo.get_attempts(connection, cid)
            parsed_attempts = [
                Attempt(
                    candidate_id=a["candidate_id"],
                    level=a["level"],
                    exam_date=datetime.fromisoformat(a["exam_date"]),
                    result=a["result"],
                )
                for a in raw_attempts
            ]
            req_obj = RegistrationRequest(
                candidate_id=cid,
                requested_level=req["requested_level"],
                registration_timestamp=reg_ts,
                waiver_code=req["waiver_codes"],
                request_id=req["request_id"],
                exam_window=req["exam_window"],
                source=req["source"],
            )
            eval_res = registration_graph.invoke({"candidate_row": cand, "attempts": parsed_attempts, "request": req_obj})["result"]

            records.append({
                "candidate_id": cid,
                "name": cand["name"],
                "country": cand["country"],
                "degree_or_experience": "Yes" if cand["degree_or_experience"] in ("Yes", True, 1) else "No",
                "source": cand["source"],
                "created_at": cand["created_at"][:10],
                "status": "Registered",
                "requested_level": req["requested_level"],
                "exam_window": req["exam_window"],
                "registration_date": str(req["registration_timestamp"])[:10],
                "waiver_code": req["waiver_codes"] or "None",
                "decision": eval_res.decision.value,
                "reason_codes": ", ".join(eval_res.reason_codes),
                "fee_tier": eval_res.fee_tier.value.title(),
                "base_fee": float(eval_res.base_fee),
                "final_fee": float(eval_res.final_fee),
                "attempt_count": att_info["count"],
                "attempt_summary": att_info["history"],
            })
        else:
            records.append({
                "candidate_id": cid,
                "name": cand["name"],
                "country": cand["country"],
                "degree_or_experience": "Yes" if cand["degree_or_experience"] in ("Yes", True, 1) else "No",
                "source": cand["source"],
                "created_at": cand["created_at"][:10],
                "status": "Not Registered",
                "requested_level": "N/A",
                "exam_window": "N/A",
                "registration_date": "N/A",
                "waiver_code": "None",
                "decision": "not_applicable",
                "reason_codes": "NO_REGISTRATION_REQUEST_ON_FILE",
                "fee_tier": "N/A",
                "base_fee": 0.00,
                "final_fee": 0.00,
                "attempt_count": att_info["count"],
                "attempt_summary": att_info["history"],
            })
    return records


def get_dashboard_stats(connection) -> dict:
    records = get_all_records(connection)
    total_candidates = len(records)
    registered_records = [r for r in records if r["status"] == "Registered"]
    total_registered = len(registered_records)
    not_registered = total_candidates - total_registered

    eligible_records = [r for r in registered_records if r["decision"] == "eligible"]
    ineligible_records = [r for r in registered_records if r["decision"] == "ineligible"]
    eligible_count = len(eligible_records)
    ineligible_count = len(ineligible_records)

    total_revenue = sum(r["final_fee"] for r in eligible_records)

    fee_tier_counts = {"Early": 0, "Standard": 0, "Late": 0}
    level_counts = {"Level I": 0, "Level II": 0, "Level III": 0}
    country_counts: dict[str, int] = {}
    new_ui_candidates = 0

    for r in records:
        if r["source"] == "ui":
            new_ui_candidates += 1
        country_counts[r["country"]] = country_counts.get(r["country"], 0) + 1

    for r in registered_records:
        tier = r["fee_tier"]
        if tier in fee_tier_counts:
            fee_tier_counts[tier] += 1
        lvl = r["requested_level"]
        if lvl in level_counts:
            level_counts[lvl] += 1

    # Top countries sorted
    sorted_countries = sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    # Recent 5 candidates
    recent_candidates = [
        {"candidate_id": r["candidate_id"], "name": r["name"], "country": r["country"], "status": r["status"], "source": r["source"]}
        for r in records[-5:]
    ]

    return {
        "total_candidates": total_candidates,
        "total_registered": total_registered,
        "not_registered": not_registered,
        "eligible_count": eligible_count,
        "ineligible_count": ineligible_count,
        "eligibility_rate_pct": round((eligible_count / total_registered * 100), 1) if total_registered > 0 else 0.0,
        "total_expected_revenue": float(total_revenue),
        "fee_tier_counts": fee_tier_counts,
        "level_counts": level_counts,
        "top_countries": dict(sorted_countries),
        "new_ui_candidates": new_ui_candidates,
        "recent_candidates": recent_candidates,
    }


def ingest_workbook_data(connection, file_bytes_or_path: bytes | str | Path) -> dict:
    if isinstance(file_bytes_or_path, (bytes, bytearray)):
        workbook = load_workbook(io.BytesIO(file_bytes_or_path), read_only=True, data_only=True)
    else:
        workbook = load_workbook(file_bytes_or_path, read_only=True, data_only=True)

    now = datetime.now(timezone.utc).isoformat()
    # Clear existing records
    connection.execute("DELETE FROM decisions_audit")
    connection.execute("DELETE FROM batch_runs")
    connection.execute("DELETE FROM talk_to_data_messages")
    connection.execute("DELETE FROM registration_requests")
    connection.execute("DELETE FROM attempt_history")
    connection.execute("DELETE FROM candidates WHERE source = 'dataset'")

    for sheet_name, table_name in (
        ("Candidates", "candidates"),
        ("Attempt History", "attempt_history"),
        ("Registration Requests", "registration_requests"),
    ):
        if sheet_name not in workbook.sheetnames:
            continue
        worksheet = workbook[sheet_name]
        headers = next(worksheet.iter_rows(values_only=True))
        for row in worksheet.iter_rows(min_row=2, values_only=True):
            record = dict(zip(headers, row))
            if table_name == "candidates":
                connection.execute(
                    """INSERT OR IGNORE INTO candidates(candidate_id, name, country, degree_or_experience, email, password_hash, source, created_at)
                       VALUES (?, ?, ?, ?, NULL, NULL, 'dataset', ?)""",
                    (record["candidate_id"], record["name"], record["country"], record["degree_or_experience"], now),
                )
            elif table_name == "attempt_history":
                connection.execute(
                    """INSERT OR IGNORE INTO attempt_history(candidate_id, level, exam_date, result)
                       SELECT ?, ?, ?, ? WHERE NOT EXISTS (
                         SELECT 1 FROM attempt_history WHERE candidate_id = ? AND level = ? AND exam_date = ? AND result = ?
                       )""",
                    (record["candidate_id"], record["level"], record["exam_date"], record["result"],
                     record["candidate_id"], record["level"], record["exam_date"], record["result"]),
                )
            else:
                request_id = f"dataset-{record['candidate_id']}"
                connection.execute(
                    """INSERT OR REPLACE INTO registration_requests(request_id, candidate_id, requested_level, exam_window, registration_timestamp, waiver_codes, source)
                       VALUES (?, ?, ?, ?, ?, ?, 'dataset')""",
                    (request_id, record["candidate_id"], record["requested_level"], record["exam_window"],
                     str(record["registration_timestamp"]), record["waiver_codes"]),
                )
    connection.commit()
    return get_dashboard_stats(connection)

