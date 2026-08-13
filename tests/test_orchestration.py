import pandas as pd

from app.orchestration import WorkflowCoordinator


def test_workflow_coordinator_keeps_rule_decision_authority():
    coordinator = WorkflowCoordinator()
    result = coordinator.run_workflow(
        [{
            "Application ID": "APP-500",
            "Candidate ID": "CAND-500",
            "Candidate Name": "Coordinator Test",
            "Exam Level": "Level 1",
            "Prerequisite Completed": "Yes",
            "Registration Date": "2026-01-10",
            "Registration Deadline": "2026-01-31",
            "Identity Document Present": "Yes",
            "Payment Status": "Paid",
            "Duplicate Registration": "No",
        }]
    )
    assert result["rule_authority"] == "rule_engine"
    assert result["status"] == "processed"


def test_duplicate_flag_and_reupload_policy_are_detected():
    df = pd.DataFrame(
        [{
            "Application ID": "APP-600",
            "Candidate ID": "CAND-600",
            "Candidate Name": "Dup Test",
            "Exam Level": "Level 1",
            "Prerequisite Completed": "Yes",
            "Registration Date": "2026-01-10",
            "Registration Deadline": "2026-01-31",
            "Identity Document Present": "Yes",
            "Payment Status": "Paid",
            "Duplicate Registration": "Yes",
        }]
    )
    coordinator = WorkflowCoordinator()
    flags = coordinator.detect_duplicate_or_reupload_flags(df)
    assert "duplicate_registration" in flags
