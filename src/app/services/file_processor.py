"""Workbook ingestion and processing orchestration."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from app.config import REQUIRED_COLUMNS
from app.db import (
    get_existing_registration_keys,
    store_assessment_result,
    store_candidate_registration,
    store_invalid_record,
    store_triggered_rule,
)
from app.services.rule_engine import evaluate_record
from app.services.validation_service import validate_record, validate_required_columns


def detect_duplicate_record_keys(workbook: pd.DataFrame) -> set[tuple[str, str]]:
    seen_application_to_candidate: dict[str, str] = {}
    seen_candidate_to_application: dict[str, str] = {}
    duplicates: set[tuple[str, str]] = set()

    for _, row in workbook.iterrows():
        application_id = str(row.get("Application ID", "") or "").strip()
        candidate_id = str(row.get("Candidate ID", "") or "").strip()

        if not application_id and not candidate_id:
            continue

        if application_id:
            prior_candidate = seen_application_to_candidate.get(application_id)
            if prior_candidate is not None and prior_candidate != candidate_id:
                duplicates.add((application_id, candidate_id))
            else:
                seen_application_to_candidate[application_id] = candidate_id

        if candidate_id:
            prior_application = seen_candidate_to_application.get(candidate_id)
            if prior_application is not None and prior_application != application_id:
                duplicates.add((application_id, candidate_id))
            else:
                seen_candidate_to_application[candidate_id] = application_id

    return duplicates


def normalize_record(raw_record: dict[str, Any]) -> dict[str, Any]:
    normalized = {}
    for key, value in raw_record.items():
        if value is None:
            normalized[key] = ""
        else:
            normalized[key] = str(value).strip()
    return normalized


def process_single_row(raw_record: dict[str, Any], source_row_number: int) -> tuple[dict[str, Any] | None, list[str] | None]:
    normalized = normalize_record(raw_record)
    validation_errors = validate_record(normalized)
    if validation_errors:
        return None, validation_errors

    candidate_record = {
        "source_row_number": source_row_number,
        "application_id": normalized.get("Application ID"),
        "candidate_id": normalized.get("Candidate ID"),
        "candidate_name": normalized.get("Candidate Name"),
        "exam_level": normalized.get("Exam Level"),
        "prerequisite_completed": normalized.get("Prerequisite Completed"),
        "registration_date": normalized.get("Registration Date"),
        "registration_deadline": normalized.get("Registration Deadline"),
        "identity_document_present": normalized.get("Identity Document Present"),
        "payment_status": normalized.get("Payment Status"),
        "duplicate_registration": normalized.get("Duplicate Registration"),
        "created_at": datetime.utcnow().isoformat(timespec="seconds"),
        "processed_at": datetime.utcnow().isoformat(timespec="seconds"),
    }

    evaluation = evaluate_record(normalized)
    candidate_registration_id = store_candidate_registration(candidate_record)
    assessment_result_id = store_assessment_result(
        candidate_registration_id=candidate_registration_id,
        outcome=str(evaluation["outcome"]),
        reason=str(evaluation["reason"]),
        rule_priority=1 if str(evaluation["outcome"]) == "INELIGIBLE" else 2 if str(evaluation["outcome"]) == "MANUAL REVIEW" else 3,
        created_at=datetime.utcnow().isoformat(timespec="seconds"),
    )

    for rule_code in evaluation["triggered_rules"]:
        store_triggered_rule(
            assessment_result_id=assessment_result_id,
            rule_code=str(rule_code),
            rule_description=f"Rule {rule_code} matched during evaluation",
            matched_value=json.dumps(normalized, ensure_ascii=False),
        )

    return candidate_record, None


def process_workbook(file_or_path: Any, file_name: str, sheet_name: str) -> dict[str, Any]:
    if hasattr(file_or_path, "read"):
        workbook = pd.read_excel(file_or_path, sheet_name=sheet_name)
    else:
        workbook = pd.read_excel(file_or_path, sheet_name=sheet_name)

    columns = list(workbook.columns)
    validate_required_columns(columns)

    duplicate_keys = detect_duplicate_record_keys(workbook)
    existing_application_ids, existing_candidate_ids = get_existing_registration_keys()

    valid_records = 0
    invalid_records = 0
    for row_number, row in workbook.iterrows():
        record = row.to_dict()
        record = {key: (None if pd.isna(value) else value) for key, value in record.items()}
        application_id = str(record.get("Application ID", "") or "").strip()
        candidate_id = str(record.get("Candidate ID", "") or "").strip()

        if application_id in existing_application_ids or candidate_id in existing_candidate_ids:
            record["Duplicate Registration"] = "Yes"
        if (application_id, candidate_id) in duplicate_keys or (application_id and application_id in existing_application_ids) or (candidate_id and candidate_id in existing_candidate_ids):
            record["Duplicate Registration"] = "Yes"

        processed, errors = process_single_row(record, int(row_number) + 2)
        if errors:
            invalid_records += 1
            store_invalid_record(int(row_number) + 2, record, errors, datetime.utcnow().isoformat(timespec="seconds"))
        else:
            valid_records += 1

    return {
        "file_name": file_name,
        "processed_count": valid_records,
        "invalid_count": invalid_records,
        "required_columns": REQUIRED_COLUMNS,
        "sheet_name": sheet_name,
    }
