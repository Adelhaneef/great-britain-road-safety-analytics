# Phase E5 — Geography and Recurrence Analysis

## 1. Objective

Identify geographic concentrations of recorded road collisions and casualties across Great Britain during 2023–2025, and examine whether districts with high KSI casualty counts repeatedly appear among the highest-count districts.

**KSI** means casualties recorded as killed or seriously injured.

## 2. Data and methodology

- Source: Cleaned Department for Transport STATS19 data loaded into MySQL.
- Period: 2023–2025.
- Collision grain: One record per collision.
- Casualty grain: One record per casualty.
- Geographic grouping: `local_authority_ons_district` from the collisions table.
- KSI definition: `casualty_severity IN (1, 2)`.
- Recurrence definition: Number of years a district appears in the annual top 20 by recorded KSI casualties.

Collision and casualty counts were aggregated separately before combining results to avoid duplicate inflation.

## 3. Main findings

### 3.1 Highest recorded KSI counts

The leading district code, `E08000025`, recorded:

| Year | Collisions | Casualties | KSI casualties |
|---|---:|---:|---:|
| 2023 | 2,199 | 3,004 | 498 |
| 2024 | 2,296 | 3,055 | 534 |
| 2025 | 2,307 | 2,985 | 473 |
| Total | 6,802 | 9,044 | 1,505 |

Its overall KSI share among recorded casualties was 16.64%.

Districts with high KSI counts do not necessarily have the highest KSI shares.

### 3.2 Geographic concentration

The 10 district codes with the highest total KSI counts accounted for:

- 33,052 recorded collisions (10.78% of all collisions).
- 9,334 KSI casualties (11.03% of all KSI casualties).

This indicates a concentration of recorded casualties in a subset of districts.

### 3.3 Recurring districts

Sixteen district codes appeared in the annual top 20 for KSI casualty counts in all three years.

This provides a reproducible way to identify districts for further investigation.

The annual top-20 ranking uses `ROW_NUMBER()` with district code as a tie-breaker. Consequently, districts tied at the cutoff are not all included.

Recurrence here means repeated appearance in an annual district ranking. It does not mean repeated collisions at the same road junction or coordinate.

## 4. Data-quality findings

- 353 distinct district-code categories were recorded.
- 14 collisions had missing coordinate pairs.
- No district codes were missing.
- 82 collisions used the nonstandard district code `EHEATHROW`.

The nonstandard records were retained rather than silently discarded or reassigned.

## 5. Reconciliation

The final geographic reconciliation query returned:

| Metric | Verified total |
|---|---:|
| Collisions | 306,710 |
| Casualties | 389,132 |
| KSI casualties | 84,592 |
| Validation status | PASS |

The geographic analysis reconciles with the validated analytical tables.

## 6. Interpretation and limitations

These findings describe recorded collision and casualty patterns, not underlying road-user risk.

Higher counts may partly reflect differences in traffic volumes, population, road-network size, or reporting practices.

KSI share is the proportion of recorded casualties classified as killed or seriously injured. It is not the probability of a road user being injured.

Geographic comparisons may also be affected by administrative boundary changes and nonstandard codes.

No causal conclusions or risk-rate rankings are made.

## 7. Stakeholder relevance

Road-safety analysts and local authorities can use these results to shortlist districts for further examination.

Potential follow-up investigations include reviewing road environments, casualty characteristics, and more precise collision locations within repeatedly high-count districts.

The findings should guide investigation rather than be treated as proof that a particular district or road is inherently more dangerous.

## 8. SQL reference

`sql/phase_e_geography.sql`

The SQL file contains the geographic profiling, district comparisons, annual rankings, recurrence analysis, data-quality checks, and reconciliation queries.
