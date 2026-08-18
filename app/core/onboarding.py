from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.auth.security import hash_password
from app.core.schemas import Candidate, SignupRequest
from app.db import candidates_repo


def create_candidate(connection, request: SignupRequest) -> Candidate:
    if candidates_repo.ui_name_country_exists(connection, request.name, request.country):
        raise ValueError("A new candidate with this name and country already exists")
    candidate_id = candidates_repo.get_next_candidate_id(connection)
    candidate = Candidate(
        candidate_id=candidate_id,
        name=request.name,
        country=request.country,
        degree_or_experience=request.degree_or_experience,
        source="ui",
    )
    candidates_repo.create_candidate(
        connection,
        {
            **candidate.model_dump(),
            "degree_or_experience": "Yes" if candidate.degree_or_experience else "No",
            "email": None,
            "password_hash": None,
            "created_at": datetime.now(timezone.utc).isoformat(),
        },
    )
    return candidate


def candidate_from_row(row) -> Candidate:
    return Candidate(
        candidate_id=row["candidate_id"],
        name=row["name"],
        country=row["country"],
        degree_or_experience=row["degree_or_experience"] == "Yes",
        source=row["source"],
    )
