"""Command-line interface."""

import argparse
import sys

from carbontrack.calculator import calculate, totals_by_scope
from carbontrack.io import load_activities, load_factors, write_results


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="carbontrack",
        description="Calculate CO2e from activity CSVs.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    calc = subparsers.add_parser("calculate", help="calculate emissions from CSV files")
    calc.add_argument("--activities", required=True, help="activity data CSV")
    calc.add_argument("--factors", required=True, help="emission factors CSV")
    calc.add_argument("--output", required=True, help="output results CSV")
    args = parser.parse_args()

    try:
        activities = load_activities(args.activities)
        factors = load_factors(args.factors)
        results = calculate(activities, factors)
        write_results(args.output, results)
        print(f"Wrote {len(results)} activity results to {args.output}")
        for scope, total in totals_by_scope(results).items():
            print(f"Scope {scope}: {total} kg CO2e ({total / 1000} t CO2e)")
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
