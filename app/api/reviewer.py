from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.auth.jwt import require_role
from app.config import get_settings
from app.core.reviewer_service import get_all_records, get_dashboard_stats, ingest_workbook_data, lookup_candidate
from app.db.connection import connect
from app.db.schema import initialize_schema
from app.db.seed_data import find_workbook
from pathlib import Path

router = APIRouter(prefix="/reviewer", tags=["reviewer"])


def _get_connection():
    connection = connect(get_settings().database_path)
    initialize_schema(connection)
    return connection


@router.get("/stats")
def stats(_: dict = Depends(require_role("staff"))):
    connection = _get_connection()
    try:
        return get_dashboard_stats(connection)
    finally:
        connection.close()


@router.get("/all-records")
def all_records(_: dict = Depends(require_role("staff"))):
    connection = _get_connection()
    try:
        return get_all_records(connection)
    finally:
        connection.close()


@router.post("/upload-workbook")
async def upload_workbook(file: UploadFile | None = None, _: dict = Depends(require_role("staff"))):
    connection = _get_connection()
    try:
        if file:
            content = await file.read()
            return ingest_workbook_data(connection, content)
        else:
            root = Path(__file__).resolve().parents[2]
            workbook_path = find_workbook(root)
            if not workbook_path or not workbook_path.exists():
                raise HTTPException(status_code=404, detail="Default workbook dataset not found")
            return ingest_workbook_data(connection, workbook_path)
    finally:
        connection.close()


@router.get("/candidates/{candidate_id}")
def candidate(candidate_id: str, _: dict = Depends(require_role("staff"))):
    connection = _get_connection()
    try:
        result = lookup_candidate(connection, candidate_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Candidate not found")
        return result
    finally:
        connection.close()

