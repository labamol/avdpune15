from __future__ import annotations

import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse

from app.api.health import router as health_router
from app.api.auth import router as auth_router
from app.api.registrations import router as registrations_router
from app.api.batch import router as batch_router
from app.api.reviewer import router as reviewer_router
from app.api.talk_to_data import router as talk_to_data_router
from app.logging.logger import configure_logging, correlation_id


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title="CFA Exam Registration API", version="1.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def add_correlation_id(request: Request, call_next):
        token = correlation_id.set(request.headers.get("X-Correlation-ID", str(uuid.uuid4())))
        try:
            response = await call_next(request)
            response.headers["X-Correlation-ID"] = correlation_id.get()
            return response
        finally:
            correlation_id.reset(token)

    @app.exception_handler(ValueError)
    async def value_error_handler(_: Request, exc: ValueError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"error": {"code": "VALIDATION_ERROR", "message": str(exc)}})

    @app.get("/", include_in_schema=False)
    def dashboard_redirect() -> RedirectResponse:
        return RedirectResponse(url="http://127.0.0.1:8501", status_code=307)

    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(registrations_router)
    app.include_router(batch_router)
    app.include_router(reviewer_router)
    app.include_router(talk_to_data_router)
    return app


app = create_app()
