from fastapi import APIRouter, Depends, HTTPException

from app.auth.jwt import require_role
from app.config import get_settings
from app.core.reviewer_service import lookup_candidate
from app.db.connection import connect
from app.db.schema import initialize_schema

router = APIRouter(prefix="/reviewer", tags=["reviewer"])


@router.get("/candidates/{candidate_id}")
def candidate(candidate_id: str, _: dict = Depends(require_role("staff"))):
    connection = connect(get_settings().database_path)
    initialize_schema(connection)
    try:
        result = lookup_candidate(connection, candidate_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Candidate not found")
        return result
    finally:
        connection.close()
