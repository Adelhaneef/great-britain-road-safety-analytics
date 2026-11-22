# Phase E6 — Road-Safety Investigation Priorities

## 1. Objective

Identify evidence-based road-safety investigation candidates using recorded collision and casualty patterns across Great Britain from 2023 to 2025.

The objective is to support further investigation, not to establish which roads are inherently most dangerous or to identify causes of collisions.

## 2. Data sources and definitions

**Source:** UK Department for Transport STATS19 collision and casualty datasets, 2023–2025.

**Database:** MySQL `road_analysis`.

**Analytical tables:**
- `collisions` — one record per collision.
- `casualties` — one record per casualty.

**Definitions:**
- **KSI casualties:** Casualties with `casualty_severity IN (1, 2)`, representing killed or seriously injured casualties.
- **KSI share:** KSI casualties divided by all recorded casualties within a group, expressed as a percentage.
- **Recorded KSI burden:** Absolute number of KSI casualties.
- **Geographic coverage:** Number of distinct district-code categories with recorded collisions or KSI casualties for a given combination.
- **Annual consistency:** Whether a combination recorded KSI casualties in each of the three years.

KSI share is a measure of severity composition among recorded casualties. It is not an exposure-adjusted road-user risk rate.

## 3. Methodology

The investigation used three analytical dimensions:

1. **Recorded burden:** Identify combinations associated with substantial recorded KSI casualty counts.
2. **Severity composition:** Compare the proportion of recorded casualties classified as KSI.
3. **Consistency:** Examine patterns across years and district-code categories.

The initial exploratory analysis grouped collisions by `road_type`, `speed_limit` and `light_conditions`.

Combinations with at least 500 recorded casualties were considered in an exploratory query, which returned the top 20 combinations ordered by KSI casualty count.

Three combinations were selected from those results to illustrate distinct investigation approaches: high absolute burden, high within-group severity share, and a combination of substantial burden and elevated severity share.

These candidates are not an exhaustive or statistically optimised shortlist of all possible road-condition combinations.

### Avoiding duplicate counts

Casualties were aggregated by `collision_index` before joining with the collision table.

This ensured that collisions involving multiple casualties were counted once in collision totals, while their individual casualties remained correctly represented in casualty totals.

## 4. Overall severity baseline

The validated three-year casualty totals were:

| Year | Total casualties | KSI casualties | KSI share |
|---|---:|---:|---:|
| 2023 | 132,977 | 27,654 | 20.80% |
| 2024 | 128,272 | 27,642 | 21.55% |
| 2025 | 127,883 | 29,296 | 22.91% |
| **Total** | **389,132** | **84,592** | **21.74%** |

The recorded KSI share increased by 2.11 percentage points between 2023 and 2025.

This is a change in the composition of recorded casualties and must not be interpreted as a change in exposure-adjusted road-user risk.

## 5. Selected investigation candidates

All three candidates involve single carriageways, identified by official STATS19 `road_type` code `6`.

| Candidate | Speed limit | Lighting condition | Collisions | Casualties | KSI casualties | KSI share |
|---|---|---|---:|---:|---:|---:|
| A | 30 mph | Daylight | 89,644 | 107,703 | 22,070 | 20.49% |
| B | 50 mph | Darkness — no lighting | 1,524 | 2,335 | 764 | 32.72% |
| C | 60 mph | Darkness — no lighting | 8,370 | 12,642 | 3,934 | 31.12% |

### Candidate A — Large recorded KSI burden

Single carriageways with a 30 mph speed limit during daylight recorded 22,070 KSI casualties.

Although the 20.49% KSI share was below the overall baseline of 21.74%, the combination represented a substantial absolute burden.

**Investigation rationale:** Examine where this recorded burden is concentrated and which road-user groups are most affected.

### Candidate B — Higher KSI share

Single carriageways with a 50 mph speed limit under darkness without lighting recorded 764 KSI casualties and a KSI share of 32.72%.

This was 10.98 percentage points above the overall baseline.

**Investigation rationale:** Examine the road environments, casualty characteristics and geographic distribution associated with this combination.

### Candidate C — Substantial burden and higher KSI share

Single carriageways with a 60 mph speed limit under darkness without lighting recorded 3,934 KSI casualties and a KSI share of 31.12%.

This was 9.38 percentage points above the overall baseline.

**Investigation rationale:** Examine the combination's substantial casualty burden and severity composition, especially in areas where recorded incidents are concentrated.

These candidates represent different reasons for investigation. Their labels are not a ranked ordering of road-user risk.

## 6. Annual consistency

| Candidate | 2023 KSI | 2024 KSI | 2025 KSI | Three-year total |
|---|---:|---:|---:|---:|
| A — 30 mph, daylight | 7,441 | 7,097 | 7,532 | 22,070 |
| B — 50 mph, darkness without lighting | 233 | 278 | 253 | 764 |
| C — 60 mph, darkness without lighting | 1,272 | 1,242 | 1,420 | 3,934 |

All three combinations recorded KSI casualties in every year.

This supports the finding that these patterns were not confined to one reporting year. It does not establish an underlying cause or a statistically significant trend.

## 7. Lighting comparisons

Daylight and darkness without lighting were compared within single carriageways at the same recorded speed limits.

| Speed limit | Daylight KSI share | Darkness without lighting KSI share | Difference |
|---|---:|---:|---:|
| 50 mph | 26.48% | 32.72% | +6.24 percentage points |
| 60 mph | 29.18% | 31.12% | +1.94 percentage points |

The unlit-darkness groups had higher recorded KSI shares in both comparisons.

However, these groups may differ in road design, traffic characteristics, road-user mix, travel patterns and other variables. The comparison does not isolate the effect of lighting.

## 8. Geographic coverage

| Candidate | District categories with collisions | District categories with KSI |
|---|---:|---:|
| A | 352 | 352 |
| B | 213 | 170 |
| C | 293 | 264 |

The patterns were recorded across multiple district-code categories.

These figures describe geographic coverage, not the number of districts with elevated severity or the number of recurring collision hotspots.

The analysis preserves nonstandard district codes from the cleaned source data rather than assigning unverified geographical names.

## 9. Data validation

The final investigation-summary SQL returned three rows.

Its results reconciled with the independently executed exploratory queries for:

- Collision counts.
- Total casualty counts.
- KSI casualty counts.
- KSI shares.
- Geographic coverage.
- Years containing recorded collisions.

The overall baseline also reconciled with the validated analytical totals of 389,132 casualties and 84,592 KSI casualties.

**Validation outcome: PASS for the checked metrics.**

## 10. Limitations

### No exposure-adjusted risk measures

The analysis does not include traffic volume, vehicle-kilometres travelled, journeys made or comparable road-user exposure denominators.

Higher casualty counts or KSI shares therefore do not establish higher underlying road-user risk.

### No causal conclusions

Relationships between recorded conditions and casualty severity are descriptive.

The analysis does not establish that speed limits, darkness or the absence of lighting caused the observed severity differences.

### Selection effects

The three candidates were selected from an exploratory set ordered by KSI counts. They should not be presented as the statistically highest-risk combinations across the complete dataset.

### Recorded speed limits

The `speed_limit` field describes the recorded speed limit, not the actual travelling speed of vehicles involved.

### Geographic interpretation

District-code coverage does not identify specific hazardous junctions, routes or collision hotspots. More detailed local investigation is necessary.

### Reporting and severity classifications

The results depend on recorded STATS19 information and its reporting and severity-classification practices. Historical comparisons should account for applicable reporting differences and guidance.

## 11. Stakeholder applications

The three candidates can support different investigation questions:

- **Candidate A:** Where are the largest recorded KSI burdens on 30 mph daylight single carriageways, and which road users are affected?
- **Candidate B:** What characterises recorded casualties on 50 mph single carriageways under darkness without lighting?
- **Candidate C:** Where do substantial KSI counts coincide with higher severity shares on 60 mph single carriageways under darkness without lighting?

Further investigations could review more precise road locations, road-user characteristics, highway environments and suitable exposure measures where available.

Any intervention decision would require additional evidence beyond these descriptive results.

## 12. SQL reference

**Primary file:** `sql/phase_e_investigation_priorities.sql`

The file reproduces the three selected investigation candidates and reports their recorded burden, severity composition, overall baseline, geographic coverage and years represented.

Supporting exploratory checks were executed during Phase E6 to validate annual counts and lighting comparisons. Those additional queries are not yet included in the primary SQL file.

## 13. Conclusion

Phase E6 identified three defensible road-safety investigation candidates using a transparent, reproducible analytical approach.

The findings demonstrate how descriptive collision and casualty data can guide investigation without confusing recorded patterns with exposure-adjusted risk or causation.

The candidates are suitable for presentation on the planned Power BI **Investigation Priorities** page, alongside explicit methodology and limitation notes.
