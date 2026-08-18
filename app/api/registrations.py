from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.agents.graph import registration_graph
from app.auth.jwt import require_role
from app.config import get_settings
from app.core.schemas import RegistrationRequest, RegistrationSubmission
from app.db import attempts_repo, candidates_repo, requests_repo
from app.db.connection import connect
from app.db.decisions_repo import write_decision
from app.db.schema import initialize_schema

router = APIRouter(prefix="/registrations", tags=["registrations"])


@router.post("")
def submit_registration(submission: RegistrationSubmission, claims: dict = Depends(require_role("candidate"))):
    connection = connect(get_settings().database_path)
    initialize_schema(connection)
    try:
        candidate_id = claims["sub"]
        row = candidates_repo.get_candidate(connection, candidate_id)
        if row is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")
        request = RegistrationRequest(candidate_id=candidate_id, requested_level=submission.requested_level,
                                      registration_timestamp=datetime.now(timezone.utc), waiver_code=submission.waiver_code,
                                      request_id=f"ui-{uuid.uuid4().hex}")
        state = registration_graph.invoke({"candidate_row": row, "attempts": attempts_repo.get_attempts(connection, candidate_id), "request": request})
        result = state["result"]
        requests_repo.create_request(connection, {"request_id": request.request_id, "candidate_id": candidate_id,
                                                  "requested_level": request.requested_level.value, "exam_window": request.exam_window,
                                                  "registration_timestamp": request.registration_timestamp.isoformat(), "waiver_codes": request.waiver_code,
                                                  "source": "ui"})
        if result.decision.value != "not_applicable":
            write_decision(connection, correlation_id=str(uuid.uuid4()), candidate_id=candidate_id,
                           request_id=request.request_id, requested_level=request.requested_level.value,
                           result=result, source="candidate_ui")
        return result
    finally:
        connection.close()
