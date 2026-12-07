from decimal import Decimal

import pytest

from carbontrack.calculator import calculate, totals_by_scope
from carbontrack.models import Activity, EmissionFactor


def factor(scope: str = "1", unit: str = "litre") -> EmissionFactor:
    return EmissionFactor(
        factor_id="F-001",
        activity_name="Demo fuel",
        unit=unit,
        kg_co2e_per_unit=Decimal("2.5"),
        scope=scope,  # type: ignore[arg-type]
        source="Synthetic test fixture; not an official factor",
        geography="TEST",
        reference_year=2026,
        dataset_version="test-1",
    )


def activity(quantity: str = "10", unit: str = "litre") -> Activity:
    return Activity(
        activity_id="A-001",
        description="Synthetic test activity",
        factor_id="F-001",
        quantity=Decimal(quantity),
        unit=unit,
        period_start="2026-01-01",
        period_end="2026-01-31",
        facility="Test facility",
    )


def test_calculates_kg_and_tonnes() -> None:
    results = calculate([activity()], {"F-001": factor()})
    assert results[0].kg_co2e == Decimal("25.0")
    assert results[0].tonnes_co2e == Decimal("0.0250")


def test_totals_are_grouped_by_scope() -> None:
    results = calculate([activity()], {"F-001": factor(scope="2")})
    assert totals_by_scope(results)["2"] == Decimal("25.0")
    assert totals_by_scope(results)["1"] == Decimal("0")


def test_unknown_factor_is_rejected() -> None:
    with pytest.raises(ValueError, match="unknown factor"):
        calculate([activity()], {})


def test_unit_mismatch_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unit mismatch"):
        calculate([activity(unit="kg")], {"F-001": factor(unit="litre")})


def test_negative_activity_is_rejected() -> None:
    with pytest.raises(ValueError, match="cannot be negative"):
        activity(quantity="-1")


def test_duplicate_factor_is_rejected_by_loader(tmp_path) -> None:
    from carbontrack.io import load_factors

    csv_file = tmp_path / "factors.csv"
    header = (
        "factor_id,activity_name,unit,kg_co2e_per_unit,scope,source,"
        "geography,reference_year,dataset_version\n"
    )
    row = "F-001,Demo,litre,2.5,1,Test,TEST,2026,v1\n"
    csv_file.write_text(header + row + row, encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate factor_id"):
        load_factors(csv_file)
