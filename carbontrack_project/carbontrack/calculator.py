"""Deterministic emissions calculation functions."""

from collections.abc import Iterable, Mapping
from decimal import Decimal

from carbontrack.models import Activity, EmissionFactor, EmissionResult


def calculate(
    activities: Iterable[Activity],
    factors: Mapping[str, EmissionFactor],
) -> list[EmissionResult]:
    """Calculate emissions; fail closed on missing factors or incompatible units."""
    results: list[EmissionResult] = []
    for activity in activities:
        factor = factors.get(activity.factor_id)
        if factor is None:
            raise ValueError(
                f"Activity {activity.activity_id!r} references unknown factor "
                f"{activity.factor_id!r}"
            )
        if activity.unit != factor.unit:
            raise ValueError(
                f"Unit mismatch for activity {activity.activity_id!r}: "
                f"{activity.unit!r} != factor unit {factor.unit!r}"
            )
        emissions = activity.quantity * factor.kg_co2e_per_unit
        results.append(EmissionResult(activity=activity, factor=factor, kg_co2e=emissions))
    return results


def totals_by_scope(results: Iterable[EmissionResult]) -> dict[str, Decimal]:
    """Return kg CO2e totals for scopes 1, 2, and 3."""
    totals = {"1": Decimal("0"), "2": Decimal("0"), "3": Decimal("0")}
    for result in results:
        totals[result.factor.scope] += result.kg_co2e
    return totals
