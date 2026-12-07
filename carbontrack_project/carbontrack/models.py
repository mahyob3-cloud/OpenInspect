"""Validated domain models for CarbonTrack."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Literal

Scope = Literal["1", "2", "3"]


def as_decimal(value: str | int | float | Decimal, field_name: str) -> Decimal:
    """Convert numeric input to Decimal and reject invalid or non-finite values."""
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field_name} must be a valid number") from exc
    if not result.is_finite():
        raise ValueError(f"{field_name} must be finite")
    return result


@dataclass(frozen=True, slots=True)
class EmissionFactor:
    factor_id: str
    activity_name: str
    unit: str
    kg_co2e_per_unit: Decimal
    scope: Scope
    source: str
    geography: str
    reference_year: int
    dataset_version: str

    def __post_init__(self) -> None:
        required_fields = (
            "factor_id", "activity_name", "unit", "source", "geography", "dataset_version"
        )
        for field_name in required_fields:
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} cannot be empty")
        value = as_decimal(self.kg_co2e_per_unit, "kg_co2e_per_unit")
        if value < 0:
            raise ValueError("kg_co2e_per_unit cannot be negative")
        object.__setattr__(self, "kg_co2e_per_unit", value)
        if self.scope not in ("1", "2", "3"):
            raise ValueError("scope must be '1', '2', or '3'")
        if self.reference_year < 1900:
            raise ValueError("reference_year must be a valid four-digit year")


@dataclass(frozen=True, slots=True)
class Activity:
    activity_id: str
    description: str
    factor_id: str
    quantity: Decimal
    unit: str
    period_start: str
    period_end: str
    facility: str

    def __post_init__(self) -> None:
        for field_name in (
            "activity_id", "description", "factor_id", "unit",
            "period_start", "period_end", "facility",
        ):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} cannot be empty")
        value = as_decimal(self.quantity, "quantity")
        if value < 0:
            raise ValueError("quantity cannot be negative")
        object.__setattr__(self, "quantity", value)
        if self.period_end < self.period_start:
            raise ValueError("period_end cannot be earlier than period_start")


@dataclass(frozen=True, slots=True)
class EmissionResult:
    activity: Activity
    factor: EmissionFactor
    kg_co2e: Decimal

    @property
    def tonnes_co2e(self) -> Decimal:
        return self.kg_co2e / Decimal("1000")
