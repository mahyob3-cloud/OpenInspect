from datetime import date

import pytest

from openqms.models import (
    Audit,
    AuditStatus,
    CorrectiveAction,
    Finding,
    FindingSeverity,
    FindingStatus,
)


def sample_audit() -> Audit:
    return Audit(
        audit_id="AUD-001",
        title="Internal process audit",
        scope="Purchasing process",
        criteria_reference="ORG-PROC-01",
        lead_auditor="Auditor A",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 1, 2),
    )


def sample_finding() -> Finding:
    return Finding(
        finding_id="FND-001",
        audit_id="AUD-001",
        requirement_reference="ORG-PROC-01 § 4",
        statement="Supplier evaluation evidence was incomplete.",
        objective_evidence="Sampled record SUP-008 had no approval attachment.",
        severity=FindingSeverity.MINOR,
    )


def test_audit_lifecycle_is_guarded() -> None:
    audit = sample_audit()
    with pytest.raises(ValueError, match="Only an in-progress"):
        audit.complete()
    started = audit.start()
    assert started.status == AuditStatus.IN_PROGRESS
    assert started.complete().status == AuditStatus.COMPLETED


def test_finding_cannot_close_without_verification() -> None:
    finding = sample_finding()
    with pytest.raises(ValueError, match="cannot be closed"):
        finding.close()


def test_corrective_action_requires_owner_and_due_date() -> None:
    action = CorrectiveAction(
        action_id="CA-001",
        description="Update supplier evaluation checklist",
        owner="Process Owner",
        due_date=date(2026, 2, 1),
    )
    with pytest.raises(ValueError, match="evidence reference is required"):
        action.mark_implemented(" ")
    implemented = action.mark_implemented("DOC-REV-03")
    assert implemented.status == "implemented"


def test_full_finding_workflow() -> None:
    finding = sample_finding().move_to_containment()
    action = CorrectiveAction(
        action_id="CA-001",
        description="Revise checklist and retrain buyers",
        owner="Procurement Manager",
        due_date=date(2026, 2, 1),
    )
    finding = finding.assign_action(action)
    with pytest.raises(ValueError, match="must be marked implemented"):
        finding.mark_implemented()
    finding = finding.assign_action(action.mark_implemented("TRAIN-REC-22"))
    finding = finding.mark_implemented()
    with pytest.raises(ValueError, match="evidence reference is required"):
        finding.verify("")
    finding = finding.verify("FOLLOW-UP-AUDIT-02")
    assert finding.close().status == FindingStatus.CLOSED


def test_audit_dates_must_be_ordered() -> None:
    with pytest.raises(ValueError, match="end_date"):
        Audit(
            audit_id="AUD-2",
            title="Bad dates",
            scope="All",
            criteria_reference="ORG-01",
            lead_auditor="Auditor",
            start_date=date(2026, 2, 2),
            end_date=date(2026, 2, 1),
        )
