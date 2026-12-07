# CarbonTrack

**A transparent, source-traceable engine for calculating greenhouse-gas emissions from activity data.**

CarbonTrack is an early-stage open-source toolkit for turning operational activity records into auditable CO2-equivalent calculations. It is designed around a simple rule: **a result is only as defensible as its emission factor, unit, boundary, and source.**

## Current capabilities
- Typed activity and emission-factor models
- Decimal-based calculations
- Explicit unit matching (no silent conversions)
- Scope classification (1, 2, or 3)
- Factor provenance: source, geography, reference year, and dataset version
- CSV input and result export
- Validation for missing factors and incompatible units

## Quick start
```bash
python -m pip install -e ".[dev]"
carbontrack calculate --activities examples/activities.csv --factors examples/factors-demo.csv --output emissions-results.csv
pytest
```

The example factor file contains **fictional demonstration values only**. Do not use it for reporting, disclosure, assurance, regulatory submissions, or business decisions. Replace it with factors from an authoritative source applicable to your geography, reporting year, organizational boundary, and methodology.

## CSV formats
Factors require: `factor_id,activity_name,unit,kg_co2e_per_unit,scope,source,geography,reference_year,dataset_version`.

Activities require: `activity_id,description,factor_id,quantity,unit,period_start,period_end,facility`.

Quantities must be non-negative. Activity and factor units must match exactly. CarbonTrack deliberately does not guess conversion rules.

## Calculation
For each activity: `kg CO2e = quantity × kg CO2e per unit`. Results are grouped by scope and reported in kg CO2e and tonnes CO2e.

This first release does not perform GWP conversions, market/location-based electricity accounting, biogenic carbon treatment, uncertainty analysis, or assurance.

## Design principles
1. **Traceability:** every result retains factor ID and source metadata.
2. **No invented defaults:** no production factor database is bundled.
3. **Explicit boundaries:** users provide activity data and select appropriate factors.
4. **Reproducibility:** Decimal arithmetic and versioned factor metadata.
5. **Honest limitations:** software output is not itself a GHG inventory or verified disclosure.

## Roadmap
- [x] Core activity and factor models
- [x] Transparent calculation engine
- [x] CSV import/export and validation
- [ ] Factor registry adapters with source snapshots
- [ ] Organizational inventory and consolidation
- [ ] Scope 2 location-based / market-based workflows
- [ ] GHG Protocol-aligned reporting exports
- [ ] API and web interface
- [ ] Review, approval, and audit trail

## Safety and intended use
CarbonTrack is a calculation aid, not legal, accounting, assurance, or environmental advice. Users are responsible for selecting appropriate factors, documenting boundaries and assumptions, and reviewing outputs against the applicable reporting standard. Never represent demo data as measured or verified emissions.

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under MIT.
