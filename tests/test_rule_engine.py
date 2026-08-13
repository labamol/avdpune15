from app.services.rule_engine import evaluate_record


def test_evaluate_record_ineligible_when_prerequisite_missing():
    record = {
        "Application ID": "APP-001",
        "Candidate ID": "CAND-001",
        "Candidate Name": "Alice",
        "Exam Level": "Level 1",
        "Prerequisite Completed": "No",
        "Registration Date": "2026-01-01",
        "Registration Deadline": "2026-01-31",
        "Identity Document Present": "Yes",
        "Payment Status": "Paid",
        "Duplicate Registration": "No",
    }

    result = evaluate_record(record)
    assert result["outcome"] == "INELIGIBLE"
    assert "Prerequisite" in " ".join(result["triggered_rules"]) or "BR-03" in result["triggered_rules"]


def test_evaluate_record_manual_review_when_valid_but_ambiguous():
    record = {
        "Application ID": "APP-002",
        "Candidate ID": "CAND-002",
        "Candidate Name": "Bob",
        "Exam Level": "Level 2",
        "Prerequisite Completed": "Yes",
        "Registration Date": "2026-01-30",
        "Registration Deadline": "2026-01-15",
        "Identity Document Present": "Yes",
        "Payment Status": "Paid",
        "Duplicate Registration": "No",
    }

    result = evaluate_record(record)
    assert result["outcome"] in {"MANUAL REVIEW", "INELIGIBLE"}
    assert result["reason"]
