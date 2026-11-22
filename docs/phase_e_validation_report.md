
# Phase E1 — MySQL Analytical Data Validation Report

## 1. Purpose

Validate the analytical MySQL tables before performing
road-safety analysis and building Power BI dashboards.

Database: road_analysis

Tables:
- collisions
- casualties

Study period: 2023–2025

Validation script: sql/phase_e_validation.sql

## 2. Dataset Reconciliation

| Metric | Verified count |
|---|---:|
| Collisions | 306,710 |
| Casualties | 389,132 |
| Collision records with duplicate primary keys | 0 |
| Casualty records with duplicate composite keys | 0 |
| Casualties without matching collisions | 0 |
| Collisions with mismatched casualty counts | 0 |

## 3. Annual Record Counts

| Year | Collisions | Casualties |
|---|---:|---:|
| 2023 | 104,258 | 132,977 |
| 2024 | 100,927 | 128,272 |
| 2025 | 101,525 | 127,883 |
| Total | 306,710 | 389,132 |

## 4. Validation Results

All 17 checks in sql/phase_e_validation.sql were executed.

Checks 1–14: PASS
Check 15: REVIEW
Checks 16–17: PASS

Validation covered:
- Overall and annual row counts
- Primary-key and composite-key uniqueness
- Referential integrity between tables
- Casualty-count reconciliation
- Collision date completeness and year consistency
- Reporting-year consistency
- Collision and casualty severity codes
- Road type, speed limit, and light-condition codes
- Casualty-type code recognition
- Coordinate quality
- Required reporting-year presence

## 5. Known Data Limitations

### 5.1 Casualty-Type Classification Ambiguity

Check 15 returned REVIEW, not FAIL.

Results:
- Total casualties: 389,132
- Unrecognised codes under the current validation rules: 0
- Records requiring classification review: 4,576

The official STATS19 reference documentation contains
conflicting descriptions for casualty_type code 23.

Code 33 is present in the historical conversion
documentation but is absent from the main casualty-type
code list.

Both codes remain unchanged in the analytical database.

These records must not be assigned unsupported road-user
labels. The ambiguity must be considered when designing
road-user categories and interpreting dashboard results.

A REVIEW result does not establish that every code
definition is fully resolved.

### 5.2 Coordinate Quality

The coordinate validation returned:
- Incomplete coordinate pairs: 14
- Complete coordinate pairs: 306,696
- Complete coordinate pairs outside the approximate
  screening bounds: 0

The coordinate check uses approximate geographical bounds,
not an authoritative Great Britain boundary polygon.

The 14 incomplete coordinate records remain in the
collision dataset but cannot be plotted using coordinates.

### 5.3 Other Known Source-Data Issues

Previous phases identified:
- 82 collision records with the non-standard
  local_authority_ons_district value EHEATHROW.
- The legacy local_authority_district field contains -1
  for all collision records.

These fields require care when performing geographical
analysis. The non-standard value must not be silently
assigned to an ordinary local authority.

## 6. Analytical Safeguards

The collisions table contains one record per collision.

The casualties table contains one record per casualty.

One collision may have multiple casualties.

When joining these tables, collision counts must not be
inflated by counting joined casualty rows.

Collision-level metrics should be calculated from the
collisions table or use distinct collision identifiers
where appropriate.

Casualty-level metrics should use casualty records.

Observed collision and casualty counts describe recorded
patterns. They do not independently measure exposure-
adjusted risk or establish causation.

## 7. Validation Conclusion

The analytical tables passed the structural, relationship,
count, date, and tested category-code checks.

The casualty-type classification review remains an
explicitly documented limitation.

The database is suitable for proceeding to descriptive
SQL analysis, provided these limitations and analytical
safeguards are respected.

## 8. Next Phase

Phase E2 — Executive Overview SQL Analysis

Planned topics:
- Annual collision and casualty totals
- Severity distributions
- Fatal and serious casualty counts
- Severity percentages
- Year-over-year comparisons
- SQL window functions
