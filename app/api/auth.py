from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.auth.jwt import create_token
from app.auth.security import verify_password
from app.config import get_settings
from app.core.onboarding import create_candidate
from app.core.schemas import LoginRequest, SignupRequest
from app.db.candidates_repo import get_candidate_by_email
from app.db.connection import connect
from app.db.schema import initialize_schema
from app.db.staff_repo import get_staff_by_email

router = APIRouter(prefix="/auth", tags=["auth"])


def _connection():
    connection = connect(get_settings().database_path)
    initialize_schema(connection)
    return connection


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(request: SignupRequest):
    connection = _connection()
    try:
        candidate = create_candidate(connection, request)
        return {"candidate_id": candidate.candidate_id, "access_token": create_token(candidate.candidate_id, "candidate"), "token_type": "bearer", "role": "candidate"}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    finally:
        connection.close()


@router.post("/login")
def login(request: LoginRequest):
    connection = _connection()
    try:
        candidate = get_candidate_by_email(connection, str(request.email))
        if candidate is None or candidate["password_hash"] is None or not verify_password(request.password, candidate["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        return {"candidate_id": candidate["candidate_id"], "access_token": create_token(candidate["candidate_id"], "candidate"), "token_type": "bearer", "role": "candidate"}
    finally:
        connection.close()


@router.post("/staff/login")
def staff_login(request: LoginRequest):
    connection = _connection()
    try:
        staff = get_staff_by_email(connection, str(request.email))
        if staff is None or not verify_password(request.password, staff["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        return {"access_token": create_token(str(staff["id"]), "staff"), "token_type": "bearer", "role": "staff"}
    finally:
        connection.close()
