# Phase H10 — Geography and Recurrence

## 1. Objective

Construct the third Power BI dashboard page to analyse temporal collision patterns, recorded road conditions, geographic KSI concentrations and recurring high-count district codes across Great Britain during 2023–2025.

The page supports descriptive road-safety investigation rather than causal inference or exposure-adjusted risk assessment.

## 2. Report implementation

Report artifact: `outputs/phase_h/road_safety_dashboard.pbix`

Report page: `03 | Geography and Recurrence`

Previous phase commit: `01eef65`

The page contains:

- Study Year Button slicer.
- Monthly average daily collision column chart.
- Weekday collision column chart.
- Hourly collision line chart.
- Interactive road-context explorer.
- Road-context and metric dropdown selectors.
- Dynamic district Top 10 KSI ranking.
- Fixed geographic recurrence table.
- Local recurrence selector.
- Full-period analytical interpretation and methodology notes.

## 3. Technical architecture

The implementation preserves:

- Five MySQL reporting views.
- Six original semantic-model tables.
- Three active single-direction relationships.
- 43 permanent analytical DAX measures.
- Existing Executive Overview and Severity and Road Users pages.
- Existing report theme and PBIX Git exclusion policy.

Two disconnected field-parameter helper tables were introduced, bringing the intended semantic-model table count to eight.

No additional MySQL views, analytical measures or relationships were required.

Compact weekday labels and hourly axis formatting improve readability without changing the analytical grain.

## 4. Field parameters

### Road Context

The dimension parameter allows users to switch between road type, posted speed limit and lighting conditions.

```dax
Road Context = {
    ("Road type", NAMEOF('FactCollisions'[road_type_label]), 0),
    ("Speed limit", NAMEOF('FactCollisions'[speed_limit_label]), 1),
    ("Lighting", NAMEOF('FactCollisions'[light_conditions_label]), 2)
}
```

### Road Metric

The metric parameter allows users to switch between collision counts, KSI casualty counts and KSI share.

```dax
Road Metric = {
    ("Collisions", NAMEOF('FactCollisions'[Total Collisions]), 0),
    ("KSI casualties", NAMEOF('FactCasualties'[KSI Casualties]), 1),
    ("KSI share (%)", NAMEOF('FactCasualties'[KSI Share]), 2)
}
```

Both parameters use native Power BI field-parameter metadata and single-selection dropdown slicers.

Count and percentage formats remain distinct.

Unknown and exceptional recorded categories are retained.

## 5. Temporal analysis

Average daily collisions are calculated using the existing measure:

```dax
Average Daily Collisions =
DIVIDE(
    [Total Collisions],
    [Calendar Days]
)
```

The calendar-day denominator accounts for unequal month lengths and the 2024 leap day.

Months are presented chronologically, weekdays follow Monday-to-Sunday ordering, and the hourly chart retains all 24 observations.

### Full-period reference results

| Metric | Result |
|---|---:|
| June average daily collisions | 305.99 |
| November average daily collisions | 302.98 |
| February average daily collisions | 261.76 |
| Pooled February calendar days | 85 |
| Friday collisions | 50,373 |
| Sunday collisions | 34,284 |
| 17:00–17:59 collisions | 26,877 |
| 04:00–04:59 collisions | 1,856 |

Calendar-day normalisation improves monthly comparability but does not account for traffic exposure.

## 6. Road-context analysis

The explorer uses existing validated DAX measures and reporting labels.

Representative full-period controls:

| Context | Collisions | KSI casualties | KSI share |
|---|---:|---:|---:|
| Single carriageway | 223,453 | 66,064 | 23.42% |
| 30 mph | 154,107 | 38,545 | 20.66% |
| 60 mph | 38,147 | 16,106 | 28.69% |
| Daylight | 218,605 | 57,268 | 20.80% |
| Darkness — no lighting | 17,005 | 7,395 | 29.36% |

The results describe recorded collision burden and casualty severity composition. Posted speed limits are not actual vehicle travel speeds.

## 7. Dynamic geographic ranking

The district bar chart uses `FactCollisions[district_display_label]` and the existing `KSI Casualties` measure.

A native Top N visual filter selects the ten highest-count district codes within the applicable Year selection.

District names and recorded codes remain identifiable.

### Full-period controls

- Birmingham (E08000025): 1,505 KSI casualties.
- Birmingham recorded collisions: 6,802.
- Birmingham recorded casualties: 9,044.
- Birmingham KSI share: 16.64%.
- Combined Top 10 KSI casualties: 9,334.
- Combined Top 10 contribution to recorded KSI: 11.03%.

The displayed full-period Top 10 counts were reconciled against Phase E5.

The native dynamic Top N filter is distinct from the deterministic SQL ROW_NUMBER methodology used for fixed annual recurrence. Boundary ties require consideration if encountered under alternative filter states.

## 8. Fixed geographic recurrence

The disconnected `DistrictRecurrence` table preserves the original Phase E5 and H2 methodology.

District codes are ranked annually by recorded KSI casualty count, with ascending district code used as the SQL tie-breaker.

Recurrence is defined as the number of years a district code appears in the annual Top 20.

| Years in annual Top 20 | District codes | Total KSI |
|---:|---:|---:|
| 3 | 16 | 12,938 |
| 2 | 4 | 2,358 |
| 1 | 4 | 1,897 |
| 0 | 329 | 67,399 |
| Total | 353 | 84,592 |

The recurrence table contains district labels, annual ranks, recurrence years and pooled KSI counts.

Its analytical period remains fixed at 2023–2025, independently of the main Year slicer.

The local recurrence selector defaults to three years.

Vertical scrolling is retained deliberately to maintain readable table text and column widths.

## 9. Visual interactions

- The Year slicer filters all five dynamic analytical charts.
- The Context and Metric slicers control only the road-context explorer.
- The recurrence selector controls only the fixed recurrence table.
- Analytical visuals do not cross-filter other visuals or slicers.
- Fixed recurrence evidence remains independent of the main analytical model.
- Report-wide slicer synchronisation is deferred to H12.

Default report state:

| Control | Selection |
|---|---|
| Study Year | All years |
| Context | Road type |
| Metric | Collisions |
| Years in Top 20 | 3 |

## 10. Principal findings

Recorded collisions peaked on Fridays and during the 17:00–17:59 interval.

June recorded the highest pooled average daily collision count.

Single carriageways accounted for the largest recorded collision burden among road types.

Sixteen district codes appeared in the annual Top 20 for KSI casualties in all three study years.

These findings identify descriptive concentrations and potential investigation priorities rather than demonstrated causes or inherent geographic risk.

## 11. Analytical limitations

- STATS19 represents recorded police-reported personal injury collisions and casualties.
- No traffic-volume, population or journey-distance denominators are available.
- KSI share describes recorded severity composition.
- Geographic rankings use recorded district codes rather than historically harmonised boundaries.
- Administrative-code changes and special identifiers, including Heathrow, remain preserved.
- District-level concentrations do not identify individual road-segment hotspots.
- Reporting and severity-recording differences may influence comparisons.
- Three years of observations do not establish long-term seasonal trends.

## 12. Functional validation

| Validation area | Result |
|---|---|
| Monthly collision controls | PASS |
| Calendar-day denominator and leap-year handling | PASS |
| Chronological sorting | PASS |
| All 24 hourly observations retained | PASS |
| Road-context parameter switching | PASS |
| Metric switching and display units | PASS |
| Dynamic district Top 10 ranking | PASS |
| Representative geographic controls | PASS |
| Fixed recurrence distribution | PASS |
| Recurrence selector functionality | PASS |
| Fixed evidence independence | PASS |
| Visual interaction isolation | PASS |
| Previous dashboard page preservation | PASS |
| Default report state restoration | PASS |
| PBIX saved | User confirmed |

Functional validation is based on user-confirmed execution of the consolidated H10 checks and visual review.

The complete H6 measure reconciliation was not repeated because the existing analytical measures and core relationships were preserved.

## 13. Version control and completion

Implementation documentation:

`docs/phase_h10_geography_recurrence.md`

Field-parameter definitions are recorded in this document for reproducibility.

The generated PBIX remains excluded from Git.

Phase H10 implementation and functional validation are complete. Repository closure requires a successful documentation commit and clean working tree.

Next phase: H11 — Investigation Priorities.