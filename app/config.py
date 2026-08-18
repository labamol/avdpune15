from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
except ImportError:
    pass



@dataclass(frozen=True)
class Settings:
    database_path: Path
    jwt_secret: str
    jwt_expiry_minutes: int
    app_timezone: str
    openai_api_key: str | None


def get_settings() -> Settings:
    default_database_path = Path(__file__).resolve().parents[1] / "data" / "cfa_registration.db"
    return Settings(
        database_path=Path(os.getenv("DATABASE_PATH", str(default_database_path))),
        jwt_secret=os.getenv("JWT_SECRET", "local-development-secret-must-be-at-least-32-bytes"),
        jwt_expiry_minutes=int(os.getenv("JWT_EXPIRY_MINUTES", "60")),
        app_timezone=os.getenv("APP_TIMEZONE", "UTC"),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
    )
