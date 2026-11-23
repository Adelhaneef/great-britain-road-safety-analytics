# Phase F — Investigation Shortlist Validation Report

## 1. Purpose

This report documents the validation of the Phase F investigation shortlist using STATS19 collision and casualty records from 2023–2025.

The screening methodology was committed before generating the Phase F shortlist.

**Methodology commit:** `4cb93b4`

The shortlist identifies recorded casualty patterns warranting further investigation. It does not measure exposure-adjusted road-user risk or establish causation.

## 2. Screening methodology

Candidates are defined by unique combinations of:

- Road type
- Speed limit
- Light conditions

Eligibility requires at least 30 recorded casualties in each of 2023, 2024, and 2025.

Eligible candidates are ranked by total recorded fatal and serious (KSI) casualties across the study period.

The top 10 candidates are selected using the deterministic tie-breaking rules documented in `docs/phase_f_screening_methodology.md`.

## 3. Validated shortlist

| ID | Road type | Speed (mph) | Light code | Collisions | Casualties | KSI | KSI share (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| F-01 | 6 | 30 | 1 | 89644 | 107703 | 22070 | 20.49 |
| F-02 | 6 | 60 | 1 | 24780 | 36567 | 10671 | 29.18 |
| F-03 | 6 | 30 | 4 | 29335 | 36404 | 9090 | 24.97 |
| F-04 | 6 | 20 | 1 | 29571 | 33084 | 6570 | 19.86 |
| F-05 | 6 | 60 | 6 | 8370 | 12642 | 3934 | 31.12 |
| F-06 | 6 | 40 | 1 | 11228 | 15760 | 3665 | 23.26 |
| F-07 | 3 | 70 | 1 | 9698 | 14920 | 2732 | 18.31 |
| F-08 | 6 | 20 | 4 | 10696 | 12358 | 2696 | 21.82 |
| F-09 | 6 | 50 | 1 | 5924 | 8900 | 2357 | 26.48 |
| F-10 | 3 | 30 | 1 | 8290 | 10461 | 1834 | 17.53 |

All shortlisted candidates meet the annual casualty threshold in all three years.

All candidates have the exposure status: **Not exposure-adjusted**.

## 4. Validation checks

### 4.1 Collision and casualty reconciliation

A separate SQL query directly joined collision records with casualty records.

Distinct collision identifiers were counted to prevent collision-count inflation.

**Result:** All 10 candidate collision counts, casualty totals, KSI totals, and annual casualty counts matched the original shortlist.

### 4.2 Ranking reconciliation

A separate SQL query independently regenerated eligible candidates and displayed the top 15 ranked combinations.

**Result:** The first 10 candidates matched the original shortlist in the same order.

Rank 10 recorded 1,834 KSI casualties, while rank 11 recorded 1,287.

The selection boundary did not require tie-breaking.

### 4.3 Annual KSI reconciliation

Annual KSI counts were independently recalculated using casualty severity codes 1 and 2.

**Result:** All annual KSI counts matched the original shortlist and reconciled to their three-year totals.

### 4.4 Category definitions

The official STATS19 data guide retained in the project was consulted and the following shortlisted category definitions were confirmed:

- Road type 6: Single carriageway
- Road type 3: Dual carriageway
- Light conditions 1: Daylight
- Light conditions 4: Darkness — lights lit
- Light conditions 6: Darkness — no lighting

Speed limits are recorded in miles per hour.

## 5. Exceptional category values

Initial category inspection identified:

- Speed limit -1: 3 collisions, 3 casualties, 1 KSI casualty.
- Light conditions -1: 22 collisions, 32 casualties, 8 KSI casualties.

The two exception groups did not overlap.

These records were retained in the candidate-generation process rather than silently excluded.

None of the 10 shortlisted combinations contains these exceptional screening codes.

The exceptional values remain relevant to the wider dataset and must be considered in future analyses.

## 6. Geographic data-quality review

| Candidate | Missing coordinates | Outside approximate bounds | EHEATHROW records | Distinct district codes |
|---|---:|---:|---:|---:|
| F-01 | 3 | 0 | 16 | 352 |
| F-02 | 1 | 0 | 0 | 303 |
| F-03 | 3 | 0 | 10 | 351 |
| F-04 | 1 | 0 | 5 | 341 |
| F-05 | 0 | 0 | 0 | 293 |
| F-06 | 2 | 0 | 0 | 347 |
| F-07 | 1 | 0 | 0 | 300 |
| F-08 | 0 | 0 | 1 | 300 |
| F-09 | 0 | 0 | 0 | 299 |
| F-10 | 0 | 0 | 2 | 314 |

Across the shortlist:

- 11 collisions have missing coordinates.
- No non-missing coordinates fell outside the approximate geographic bounds used in the query.
- 34 collisions contain the exceptional `EHEATHROW` district identifier.

The approximate coordinate bounds are quality-control checks rather than official geographical boundaries.

These issues do not automatically invalidate casualty counts, but they may limit geographic analysis.

The district-code counts represent distinct recorded identifiers, not independently validated administrative districts.

## 7. Interpretation limitations

The following limitations apply to all shortlisted candidates:

1. Counts are not adjusted for traffic volume, journey distance, or road-network exposure.
2. Higher KSI burden does not necessarily indicate greater individual road-user risk.
3. KSI share represents the severity distribution of recorded casualties, not the probability of injury.
4. Annual recurrence describes repeated recorded volume, not statistically established excess risk.
5. Three years of observations do not establish long-term trends.
6. Collision and casualty reporting practices and severity classification may affect comparisons.
7. Geographic categories may contain data-quality issues.
8. Descriptive associations do not establish causal relationships.

Further interpretation should also reference the STATS19 methodology, reporting differences, and data-quality limitations documented in earlier project phases.

## 8. Validation outcome

**Numerical shortlist validation: PASSED**

The 10 shortlisted candidate groups passed the completed independent SQL reconciliation, eligibility, ranking, annual KSI, and category-definition checks.

The data-quality observations have been documented.

The shortlist is suitable for proceeding to descriptive finding-card preparation, subject to the stated limitations.

This does not represent statistical validation of relative road-user risk or causal interpretation.

## 9. Next stage

Prepare one finding card for each shortlisted candidate.

Every card must document:

1. Observed finding.
2. Evidence and reporting period.
3. Why the finding warrants investigation.
4. Alternative explanations.
5. Limitations and data-quality concerns.
6. Additional evidence required.

All claims must remain traceable to validated project results.