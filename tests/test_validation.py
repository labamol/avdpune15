from app.services.validation_service import validate_required_columns

EXPECTED_HEADERS = [
    "Application ID",
    "Candidate ID",
    "Candidate Name",
    "Exam Level",
    "Prerequisite Completed",
    "Registration Date",
    "Registration Deadline",
    "Identity Document Present",
    "Payment Status",
    "Duplicate Registration",
]


def test_validate_required_columns_accepts_expected_headers():
    validate_required_columns(EXPECTED_HEADERS)


def test_validate_required_columns_rejects_missing_headers():
    try:
        validate_required_columns(["Application ID", "Candidate ID"])
    except ValueError:
        return
    raise AssertionError("Expected ValueError for missing required headers")
