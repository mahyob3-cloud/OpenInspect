from datetime import datetime, timezone
from decimal import Decimal

import pytest

from ticpy.inspection import (
    InspectionRecord,
    Measurement,
    MeasurementDecision,
    NumericAcceptanceRule,
    evaluate_measurement,
)


def measurement(value: str = "10.0", unit: str = "mm") -> Measurement:
    return Measurement(
        measurement_id="M-001",
        parameter="length",
        value=Decimal(value),
        unit=unit,
        measured_by="Inspector A",
        measured_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )


def rule() -> NumericAcceptanceRule:
    return NumericAcceptanceRule(
        rule_id="RULE-001",
        parameter="length",
        unit="mm",
        lower_limit=Decimal("9.5"),
        upper_limit=Decimal("10.5"),
        source_reference="User-supplied specification § 4.2",
    )


def test_measurement_inside_limits_is_accepted() -> None:
    assert evaluate_measurement(measurement(), rule()) == MeasurementDecision.ACCEPT


def test_measurement_outside_limits_is_rejected() -> None:
    assert evaluate_measurement(measurement("11"), rule()) == MeasurementDecision.REJECT


def test_unit_mismatch_is_rejected() -> None:
    with pytest.raises(ValueError, match="unit does not match"):
        evaluate_measurement(measurement(unit="cm"), rule())


def test_rule_requires_at_least_one_limit() -> None:
    with pytest.raises(ValueError, match="at least one"):
        NumericAcceptanceRule(
            rule_id="R",
            parameter="length",
            unit="mm",
            source_reference="Spec",
        )


def test_inspection_record_serializes_decimal_and_dates() -> None:
    record = InspectionRecord(
        inspection_id="INSP-001",
        asset_reference="ASSET-001",
        inspector="Inspector A",
        procedure_reference="PROC-01",
        inspected_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        measurements=(measurement(),),
    )
    payload = record.to_dict()
    assert payload["measurements"][0]["value"] == "10.0"
    assert payload["inspected_at"].endswith("+00:00")
