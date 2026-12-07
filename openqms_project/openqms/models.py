"""Immutable domain entities and guarded workflow transitions."""

from dataclasses import dataclass, replace
from datetime import date
from enum import StrEnum


class AuditStatus(StrEnum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class FindingSeverity(StrEnum):
    OBSERVATION = "observation"
    MINOR = "minor"
    MAJOR = "major"
    CRITICAL = "critical"


class FindingStatus(StrEnum):
    OPEN = "open"
    CONTAINMENT = "containment"
    ACTION_PLANNED = "action_planned"
    IMPLEMENTED = "implemented"
    VERIFIED = "verified"
    CLOSED = "closed"


@dataclass(frozen=True, slots=True)
class Audit:
    audit_id: str
    title: str
    scope: str
    criteria_reference: str
    lead_auditor: str
    start_date: date
    end_date: date
    status: AuditStatus = AuditStatus.PLANNED

    def __post_init__(self) -> None:
        for name in ("audit_id", "title", "scope", "criteria_reference", "lead_auditor"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} cannot be empty")
        if self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date")

    def start(self) -> "Audit":
        if self.status != AuditStatus.PLANNED:
            raise ValueError("Only a planned audit can be started")
        return replace(self, status=AuditStatus.IN_PROGRESS)

    def complete(self) -> "Audit":
        if self.status != AuditStatus.IN_PROGRESS:
            raise ValueError("Only an in-progress audit can be completed")
        return replace(self, status=AuditStatus.COMPLETED)

    def cancel(self) -> "Audit":
        if self.status not in (AuditStatus.PLANNED, AuditStatus.IN_PROGRESS):
            raise ValueError("Only an open audit can be cancelled")
        return replace(self, status=AuditStatus.CANCELLED)


@dataclass(frozen=True, slots=True)
class CorrectiveAction:
    action_id: str
    description: str
    owner: str
    due_date: date
    status: str = "planned"
    completion_evidence: str = ""

    def __post_init__(self) -> None:
        for name in ("action_id", "description", "owner"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} cannot be empty")

    def mark_implemented(self, evidence_reference: str) -> "CorrectiveAction":
        if self.status != "planned":
            raise ValueError("Only a planned action can be marked implemented")
        if not evidence_reference.strip():
            raise ValueError("Implementation evidence reference is required")
        return replace(
            self,
            status="implemented",
            completion_evidence=evidence_reference.strip(),
        )


@dataclass(frozen=True, slots=True)
class Finding:
    finding_id: str
    audit_id: str
    requirement_reference: str
    statement: str
    objective_evidence: str
    severity: FindingSeverity
    status: FindingStatus = FindingStatus.OPEN
    corrective_action: CorrectiveAction | None = None
    verification_evidence: str = ""

    def __post_init__(self) -> None:
        for name in (
            "finding_id", "audit_id", "requirement_reference", "statement", "objective_evidence"
        ):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} cannot be empty")

    def move_to_containment(self) -> "Finding":
        if self.status != FindingStatus.OPEN:
            raise ValueError("Containment can only follow an open finding")
        return replace(self, status=FindingStatus.CONTAINMENT)

    def assign_action(self, action: CorrectiveAction) -> "Finding":
        if self.status not in (FindingStatus.OPEN, FindingStatus.CONTAINMENT):
            raise ValueError("Corrective action can only be assigned to an open finding")
        return replace(
            self,
            corrective_action=action,
            status=FindingStatus.ACTION_PLANNED,
        )

    def mark_implemented(
        self,
        action: CorrectiveAction | None = None,
    ) -> "Finding":
        selected_action = action or self.corrective_action
        if self.status != FindingStatus.ACTION_PLANNED or selected_action is None:
            raise ValueError("A planned corrective action is required")
        if selected_action.status != "implemented":
            raise ValueError("Corrective action must be marked implemented first")
        return replace(
            self,
            corrective_action=selected_action,
            status=FindingStatus.IMPLEMENTED,
        )

    def verify(self, evidence_reference: str) -> "Finding":
        if self.status != FindingStatus.IMPLEMENTED:
            raise ValueError("Only an implemented finding can be verified")
        if not evidence_reference.strip():
            raise ValueError("Verification evidence reference is required")
        return replace(
            self,
            status=FindingStatus.VERIFIED,
            verification_evidence=evidence_reference.strip(),
        )

    def close(self) -> "Finding":
        if self.status != FindingStatus.VERIFIED or not self.verification_evidence:
            raise ValueError("A finding cannot be closed before documented verification")
        return replace(self, status=FindingStatus.CLOSED)
