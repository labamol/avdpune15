"""Validation helpers for workbook and record integrity."""

from app.config import REQUIRED_COLUMNS


def validate_required_columns(columns: list[str]) -> None:
    missing = [column for column in REQUIRED_COLUMNS if column not in columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")


def validate_record(record: dict[str, object]) -> list[str]:
    errors: list[str] = []
    for column in REQUIRED_COLUMNS:
        value = record.get(column)
        if value is None or (isinstance(value, str) and not value.strip()):
            errors.append(f"Missing required value: {column}")
    return errors
