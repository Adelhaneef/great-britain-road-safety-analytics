# Phase E2 — Executive Overview SQL Analysis

## 1. Objective

Analyse recorded road collisions and casualties in Great Britain from 2023 to 2025, focusing on annual trends, severity distributions, and changes in killed or seriously injured (KSI) casualties.

**Database:** `road_analysis`  
**SQL script:** `sql/phase_e_executive_overview.sql`  
**Tables:** `collisions`, `casualties`

## 2. Annual Collision and Casualty Trends

| Year | Collisions | Casualties |
|---|---:|---:|
| 2023 | 104,258 | 132,977 |
| 2024 | 100,927 | 128,272 |
| 2025 | 101,525 | 127,883 |

Recorded collisions decreased by 3.19% in 2024 before increasing by 0.59% in 2025.

Recorded casualties decreased by 3.54% in 2024 and by a further 0.30% in 2025.

## 3. Collision Severity

| Year | Fatal collisions | Serious collisions | Slight collisions |
|---|---:|---:|---:|
| 2023 | 1,522 | 23,438 | 79,298 |
| 2024 | 1,502 | 23,567 | 75,858 |
| 2025 | 1,453 | 25,191 | 74,881 |

Fatal collision counts decreased across the study period, while serious collision counts increased.

Collision severity describes the overall collision classification and must not be confused with casualty severity.

## 4. Casualty Severity

| Year | Fatal casualties | Serious casualties | Slight casualties |
|---|---:|---:|---:|
| 2023 | 1,624 | 26,030 | 105,323 |
| 2024 | 1,602 | 26,040 | 100,630 |
| 2025 | 1,538 | 27,758 | 98,587 |

The number of recorded serious casualties increased in 2025, despite the reduction in total recorded casualties.

## 5. Killed or Seriously Injured (KSI) Casualties

KSI is defined as casualties with `casualty_severity` equal to 1 (fatal) or 2 (serious).

| Year | KSI casualties | YoY change | Share of casualties |
|---|---:|---:|---:|
| 2023 | 27,654 | N/A | 20.80% |
| 2024 | 27,642 | −0.04% | 21.55% |
| 2025 | 29,296 | +5.98% | 22.91% |

**Key finding:** KSI casualties increased by 5.98% between 2024 and 2025, while total casualties decreased by 0.30%.

The KSI share also increased from 20.80% in 2023 to 22.91% in 2025.

This indicates a change in the severity composition of recorded casualties and warrants further descriptive investigation.

## 6. SQL Techniques Applied

- `GROUP BY` for annual and severity-level aggregation.
- `COUNT(DISTINCT collision_index)` for collision-level metrics.
- `COUNT(*)` for casualty-level metrics.
- Common Table Expressions (`WITH`) for readable, modular queries.
- `LAG()` for previous-year comparisons.
- `SUM() OVER (PARTITION BY ...)` for annual severity percentages.
- `CASE` for severity labels and conditional counts.
- `NULLIF()` to prevent division by zero.
- Separate aggregation of collisions and casualties to avoid duplicate inflation.

## 7. Validation

All seven Executive Overview queries were executed and their results verified against the previously validated dataset.

Annual collision and casualty totals reconcile with Phase E1.

The annual severity reconciliation query returned PASS for 2023, 2024, and 2025.

## 8. Interpretation and Limitations

- Results describe recorded STATS19 collisions and casualties, not all road incidents.
- Counts do not measure exposure-adjusted risk.
- Casualty severity shares describe the composition of recorded casualties, not the probability of injury per journey.
- Descriptive changes do not establish causation.
- Reporting practices, classification changes, and source-data limitations must be considered before drawing stronger conclusions.
- Comparisons involving 2025 should be interpreted in light of the publication and revision status of the underlying data.

## 9. Next Phase

**Phase E3 — Severity and Road Users**

Investigate which road-user categories account for the greatest numbers of fatal and serious casualties, distinguishing absolute counts from severity shares.

Resolve or explicitly isolate ambiguous casualty-type classifications before grouping road users.
