"""CSV readers and writers with explicit schemas."""

import csv
from collections.abc import Iterable
from pathlib import Path

from carbontrack.models import Activity, EmissionFactor, EmissionResult, as_decimal

FACTOR_FIELDS = {
    "factor_id", "activity_name", "unit", "kg_co2e_per_unit", "scope",
    "source", "geography", "reference_year", "dataset_version",
}
ACTIVITY_FIELDS = {
    "activity_id", "description", "factor_id", "quantity", "unit",
    "period_start", "period_end", "facility",
}


def _rows(path: str | Path, required: set[str]) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: missing required columns: {', '.join(sorted(missing))}")
        return list(reader)


def load_factors(path: str | Path) -> dict[str, EmissionFactor]:
    factors: dict[str, EmissionFactor] = {}
    for row in _rows(path, FACTOR_FIELDS):
        factor = EmissionFactor(
            factor_id=row["factor_id"],
            activity_name=row["activity_name"],
            unit=row["unit"],
            kg_co2e_per_unit=as_decimal(row["kg_co2e_per_unit"], "kg_co2e_per_unit"),
            scope=row["scope"],  # type: ignore[arg-type]
            source=row["source"],
            geography=row["geography"],
            reference_year=int(row["reference_year"]),
            dataset_version=row["dataset_version"],
        )
        if factor.factor_id in factors:
            raise ValueError(f"Duplicate factor_id: {factor.factor_id}")
        factors[factor.factor_id] = factor
    return factors


def load_activities(path: str | Path) -> list[Activity]:
    activities = []
    for row in _rows(path, ACTIVITY_FIELDS):
        activities.append(
            Activity(
                activity_id=row["activity_id"],
                description=row["description"],
                factor_id=row["factor_id"],
                quantity=as_decimal(row["quantity"], "quantity"),
                unit=row["unit"],
                period_start=row["period_start"],
                period_end=row["period_end"],
                facility=row["facility"],
            )
        )
    return activities


def write_results(path: str | Path, results: Iterable[EmissionResult]) -> None:
    fields = [
        "activity_id", "description", "facility", "period_start", "period_end",
        "quantity", "unit", "factor_id", "factor_value_kg_co2e_per_unit",
        "factor_source", "factor_geography", "factor_reference_year",
        "factor_dataset_version", "scope", "kg_co2e", "tonnes_co2e",
    ]
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for result in results:
            activity, factor = result.activity, result.factor
            writer.writerow({
                "activity_id": activity.activity_id,
                "description": activity.description,
                "facility": activity.facility,
                "period_start": activity.period_start,
                "period_end": activity.period_end,
                "quantity": str(activity.quantity),
                "unit": activity.unit,
                "factor_id": factor.factor_id,
                "factor_value_kg_co2e_per_unit": str(factor.kg_co2e_per_unit),
                "factor_source": factor.source,
                "factor_geography": factor.geography,
                "factor_reference_year": factor.reference_year,
                "factor_dataset_version": factor.dataset_version,
                "scope": factor.scope,
                "kg_co2e": str(result.kg_co2e),
                "tonnes_co2e": str(result.tonnes_co2e),
            })
