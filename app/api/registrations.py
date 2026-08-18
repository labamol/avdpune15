from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.agents.graph import registration_graph
from app.auth.jwt import require_role
from app.config import get_settings
from app.core.schemas import Attempt, RegistrationRequest, RegistrationSubmission




from app.db import attempts_repo, candidates_repo, requests_repo
from app.db.connection import connect
from app.db.decisions_repo import write_decision
from app.db.schema import initialize_schema

router = APIRouter(prefix="/registrations", tags=["registrations"])


@router.get("/candidate-info")
def candidate_info(claims: dict = Depends(require_role("candidate"))):
    connection = connect(get_settings().database_path)
    initialize_schema(connection)
    try:
        candidate_id = claims["sub"]
        row = candidates_repo.get_candidate(connection, candidate_id)
        if row is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")
        attempts_rows = attempts_repo.get_attempts(connection, candidate_id)
        attempts = []
        for a in attempts_rows:
            exam_date = a["exam_date"]
            if isinstance(exam_date, str):
                exam_date = datetime.fromisoformat(exam_date)
            attempts.append(
                {"candidate_id": a["candidate_id"], "level": a["level"], "exam_date": exam_date.isoformat(), "result": a["result"]}
            )

        passed_levels = {a["level"] for a in attempts if a["result"] == "Pass"}
        if "Level II" in passed_levels:
            if "Level III" in passed_levels:
                recommended_level = "Completed All Levels"
            else:
                recommended_level = "Level III"
        elif "Level I" in passed_levels:
            recommended_level = "Level II"
        else:
            recommended_level = "Level I"

        # Check existing requests
        existing_requests_rows = requests_repo.get_requests_for_candidate(connection, candidate_id)
        existing_registration = None
        if existing_requests_rows:
            last_req = existing_requests_rows[-1]
            try:
                reg_ts = datetime.fromisoformat(last_req["registration_timestamp"])
            except Exception:
                reg_ts = datetime.now(timezone.utc)
            req_obj = RegistrationRequest(
                candidate_id=candidate_id,
                requested_level=last_req["requested_level"],
                registration_timestamp=reg_ts,
                waiver_code=last_req["waiver_codes"],
                request_id=last_req["request_id"],
                exam_window=last_req["exam_window"],
                source=last_req["source"],
            )
            parsed_attempts_for_graph = [
                Attempt(
                    candidate_id=a["candidate_id"],
                    level=a["level"],
                    exam_date=datetime.fromisoformat(a["exam_date"]),
                    result=a["result"],
                ) for a in attempts
            ]
            eval_result = registration_graph.invoke(
                {"candidate_row": row, "attempts": parsed_attempts_for_graph, "request": req_obj}
            )["result"]
            existing_registration = {
                "request_id": last_req["request_id"],
                "requested_level": last_req["requested_level"],
                "exam_window": last_req["exam_window"],
                "registration_timestamp": last_req["registration_timestamp"],
                "waiver_codes": last_req["waiver_codes"],
                "source": last_req["source"],
                "decision": eval_result.model_dump(mode="json"),
            }

        # Determine effective registration timestamp from DB if candidate already registered
        if existing_requests_rows:
            last_req = existing_requests_rows[-1]
            try:
                eff_ts = datetime.fromisoformat(last_req["registration_timestamp"])
            except Exception:
                eff_ts = datetime.now(timezone.utc)
            date_source = "database"
            display_date = last_req["registration_timestamp"]
        else:
            eff_ts = datetime.now(timezone.utc)
            date_source = "current"
            display_date = eff_ts.strftime("%Y-%m-%d %H:%M")

        if eff_ts.tzinfo is not None:
            eff_ts_naive = eff_ts.astimezone().replace(tzinfo=None)
        else:
            eff_ts_naive = eff_ts

        early = datetime(2026, 7, 15, 23, 59, 59)
        standard = datetime(2026, 9, 15, 23, 59, 59)
        late = datetime(2026, 10, 15, 23, 59, 59)

        if eff_ts_naive <= early:
            tier_name = "Early"
            base_fee = 900.00
            tier_desc = "<= July 15, 2026 ($900)"
            status_desc = "Early Bird Discount"
        elif eff_ts_naive <= standard:
            tier_name = "Standard"
            base_fee = 1200.00
            tier_desc = "July 16, 2026 – September 15, 2026 ($1,200)"
            status_desc = "Regular Registration"
        elif eff_ts_naive <= late:
            tier_name = "Late"
            base_fee = 1500.00
            tier_desc = "September 16, 2026 – October 15, 2026 ($1,500)"
            status_desc = "Late Registration"
        else:
            tier_name = "Post-Deadline"
            base_fee = 0.00
            tier_desc = "After October 15, 2026 (Registration Closed)"
            status_desc = "Ineligible / Closed"

        waiver_code = existing_requests_rows[-1]["waiver_codes"] if existing_requests_rows else None
        discount_amount = 0.00
        discount_name = None
        if waiver_code and row["source"] == "dataset":
            code = waiver_code.split(";")[0].strip()
            if code == "SCHOLAR25":
                discount_amount = round(base_fee * 0.25, 2)
                discount_name = "SCHOLAR25 (25% off)"
            elif code == "PARTNER100":
                discount_amount = 100.00
                discount_name = "PARTNER100 ($100 off)"
        final_payable = max(0.00, base_fee - discount_amount)

        fee_preview = {
            "registration_date": display_date,
            "date_source": date_source,
            "tier_name": tier_name,
            "tier_description": tier_desc,
            "status_description": status_desc,
            "base_fee": base_fee,
            "discount_amount": discount_amount,
            "discount_name": discount_name,
            "final_payable": final_payable,
        }


        return {
            "candidate_id": candidate_id,
            "name": row["name"],
            "country": row["country"],
            "degree_or_experience": row["degree_or_experience"] in (True, "Yes", 1),
            "attempts": attempts,
            "passed_levels": list(passed_levels),
            "recommended_level": recommended_level,
            "is_registered": existing_registration is not None,
            "existing_registration": existing_registration,
            "fee_preview": fee_preview,
        }
    finally:
        connection.close()




@router.post("")
def submit_registration(submission: RegistrationSubmission, claims: dict = Depends(require_role("candidate"))):
    connection = connect(get_settings().database_path)
    initialize_schema(connection)
    try:
        candidate_id = claims["sub"]
        row = candidates_repo.get_candidate(connection, candidate_id)
        if row is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")
        
        existing_requests_rows = requests_repo.get_requests_for_candidate(connection, candidate_id)
        if existing_requests_rows and row["source"] == "dataset":
            prior_req = existing_requests_rows[-1]
            try:
                reg_time = datetime.fromisoformat(prior_req["registration_timestamp"])
            except Exception:
                reg_time = datetime.now(timezone.utc)
            waiver = prior_req["waiver_codes"]
            source = prior_req["source"]
        else:
            reg_time = datetime.now(timezone.utc)
            waiver = submission.waiver_code
            source = "ui"

        request = RegistrationRequest(
            candidate_id=candidate_id,
            requested_level=submission.requested_level,
            registration_timestamp=reg_time,
            waiver_code=waiver,
            request_id=f"ui-{uuid.uuid4().hex}",
            source=source,
        )
        state = registration_graph.invoke({"candidate_row": row, "attempts": attempts_repo.get_attempts(connection, candidate_id), "request": request})
        result = state["result"]
        requests_repo.create_request(connection, {"request_id": request.request_id, "candidate_id": candidate_id,
                                                  "requested_level": request.requested_level.value, "exam_window": request.exam_window,
                                                  "registration_timestamp": request.registration_timestamp.isoformat(), "waiver_codes": request.waiver_code,
                                                  "source": source})
        if result.decision.value != "not_applicable":
            write_decision(connection, correlation_id=str(uuid.uuid4()), candidate_id=candidate_id,
                           request_id=request.request_id, requested_level=request.requested_level.value,
                           result=result, source="candidate_ui")
        return result
    finally:
        connection.close()


