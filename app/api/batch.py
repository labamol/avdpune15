from fastapi import APIRouter, Depends, HTTPException

from app.auth.jwt import require_role
from app.config import get_settings
from app.core.batch_service import run_batch
from app.db.batch_runs_repo import get_batch_run
from app.db.connection import connect
from app.db.schema import initialize_schema

router = APIRouter(prefix="/batch", tags=["batch"])


@router.post("/run")
def run(_: dict = Depends(require_role("staff"))):
    connection = connect(get_settings().database_path)
    initialize_schema(connection)
    try:
        return run_batch(connection)
    finally:
        connection.close()


@router.get("/summary/{run_id}")
def summary(run_id: str, _: dict = Depends(require_role("staff"))):
    connection = connect(get_settings().database_path)
    try:
        result = get_batch_run(connection, run_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Batch run not found")
        return result
    finally:
        connection.close()
