"""Structured inspection and measurement evaluation primitives."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import StrEnum
from typing import Any


class MeasurementDecision(StrEnum):
    ACCEPT = "accept"
    REJECT = "reject"
    REVIEW = "review"


@dataclass(frozen=True, slots=True)
class NumericAcceptanceRule:
    rule_id: str
    parameter: str
    unit: str
    lower_limit: Decimal | None = None
    upper_limit: Decimal | None = None
    source_reference: str = ""

    def __post_init__(self) -> None:
        for name in ("rule_id", "parameter", "unit", "source_reference"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} cannot be empty")
        if self.lower_limit is None and self.upper_limit is None:
            raise ValueError("at least one acceptance limit is required")
        if (
            self.lower_limit is not None
            and self.upper_limit is not None
            and self.lower_limit > self.upper_limit
        ):
            raise ValueError("lower_limit cannot exceed upper_limit")


@dataclass(frozen=True, slots=True)
class Measurement:
    measurement_id: str
    parameter: str
    value: Decimal
    unit: str
    measured_by: str
    measured_at: datetime

    def __post_init__(self) -> None:
        for name in ("measurement_id", "parameter", "unit", "measured_by"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} cannot be empty")
        if not self.value.is_finite():
            raise ValueError("measurement value must be finite")
        if self.measured_at.tzinfo is None:
            raise ValueError("measured_at must include timezone information")


@dataclass(frozen=True, slots=True)
class InspectionRecord:
    inspection_id: str
    asset_reference: str
    inspector: str
    procedure_reference: str
    inspected_at: datetime
    measurements: tuple[Measurement, ...] = ()
    notes: str = ""

    def __post_init__(self) -> None:
        for name in (
            "inspection_id", "asset_reference", "inspector", "procedure_reference"
        ):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} cannot be empty")
        if self.inspected_at.tzinfo is None:
            raise ValueError("inspected_at must include timezone information")

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-friendly representation; Decimal values become strings."""
        raw = asdict(self)
        raw["inspected_at"] = self.inspected_at.isoformat()
        raw["measurements"] = [
            {
                **asdict(item),
                "value": str(item.value),
                "measured_at": item.measured_at.isoformat(),
            }
            for item in self.measurements
        ]
        return raw


def evaluate_measurement(
    measurement: Measurement,
    rule: NumericAcceptanceRule,
) -> MeasurementDecision:
    """Evaluate against caller-supplied limits; never infer missing criteria."""
    if measurement.parameter != rule.parameter:
        raise ValueError("measurement parameter does not match rule")
    if measurement.unit != rule.unit:
        raise ValueError("measurement unit does not match rule")
    if rule.lower_limit is not None and measurement.value < rule.lower_limit:
        return MeasurementDecision.REJECT
    if rule.upper_limit is not None and measurement.value > rule.upper_limit:
        return MeasurementDecision.REJECT
    return MeasurementDecision.ACCEPT
