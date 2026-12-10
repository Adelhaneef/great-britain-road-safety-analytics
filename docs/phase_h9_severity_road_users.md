# Phase H9 — Severity and Road Users

## 1. Project context

- Project: Great Britain Road Safety Analytics
- Study period: 2023–2025
- Data source: Department for Transport STATS19
- Previous phase: H7–H8 — Dashboard Design and Executive Overview
- Baseline commit: `fc652f8`
- Implementation and functional validation: Complete

## 2. Objective

Construct the second Power BI report page to identify which road-user groups account for the greatest recorded KSI burden and compare recorded casualty severity composition across groups and years.

The intended stakeholders are road-safety analysts, local authorities, transport planners and policymakers.

## 3. Report implementation

Report artifact:

`outputs/phase_h/road_safety_dashboard.pbix`

Report page:

`02 | Severity and Road Users`

The page contains:

- Professional header and study-period information.
- Horizontal Year Button slicer.
- Road-user group dropdown slicer.
- Horizontal KSI casualty count chart.
- Horizontal KSI share chart.
- Road-user severity reconciliation matrix.
- Annual KSI casualty column chart.
- Annual severity composition 100% stacked column chart.
- Fixed full-period analytical interpretation panel.
- Source and methodology footer.

All 11 established road-user groups are retained without arbitrary sample-size exclusions.

## 4. Preserved technical architecture

The implementation preserves:

- Five MySQL reporting views.
- Six-table Power BI semantic model.
- Three active single-direction relationships.
- 43 permanent DAX measures.
- Existing Executive Overview page.
- Existing report theme.
- Existing PBIX Git exclusion policy.

No additional datasets, permanent measures, relationships or database modifications were required.

## 5. Measures and fields

The primary analytical fields are:

- `DimDate[Year]`
- `FactCasualties[road_user_group]`
- `FactCasualties[casualty_severity_label]`

The page reuses the existing validated measures:

| Measure | Purpose |
|---|---|
| Total Casualties | Recorded casualty burden |
| Fatal Casualties | Recorded fatal casualties |
| Serious Casualties | Recorded serious casualties |
| Slight Casualties | Recorded slight casualties |
| KSI Casualties | Killed or seriously injured casualties |
| KSI Share | Within-group recorded severity composition |
| Contribution to KSI | Contribution to overall recorded KSI burden |
| Casualty Severity Share | Severity-category composition |

KSI share uses the applicable total casualty denominator.

Contribution to KSI removes the road-user group filter from the denominator while preserving applicable date and collision-context filters.

Matrix grand totals recompute percentages from the underlying counts rather than averaging group percentages.

## 6. Visual design

The page follows the Phase H7 design system:

- Canvas: 1440 × 900 pixels.
- Outer margins: 24 pixels.
- Standard visual spacing: 16 pixels.
- Font: Segoe UI.
- Canvas background: `#F5F7FA`.
- Primary navy: `#163E56`.
- KSI share emphasis: `#946114`.
- Visual background: `#FFFFFF`.
- Borders: `#E2E8F0`.

Severity colours:

| Severity | Colour |
|---|---|
| Fatal | `#B73E45` |
| Serious | `#D99A38` |
| Slight | `#799DB3` |

Exact counts use thousands separators. Percentages are displayed to two decimal places.

Practical layout improvements made during implementation:

- Slicer titles were positioned horizontally beside their controls.
- The horizontal bar chart heights were increased to 350 pixels to accommodate all 11 categories.
- Both bar charts use consistent road-user ordering.
- The KSI share chart uses a fixed percentage scale.
- The reconciliation matrix was given additional vertical space.
- The interpretation panel was relocated to the upper-right section to improve space utilisation.
- Native bar-chart category label alignment was retained.

## 7. Analytical results

### 7.1 Full-period reconciliation

| Metric | Result |
|---|---:|
| Total casualties | 389,132 |
| Fatal casualties | 4,764 |
| Serious casualties | 79,828 |
| Slight casualties | 304,540 |
| KSI casualties | 84,592 |
| KSI share | 21.74% |
| Total KSI contribution | 100.00% |

### 7.2 Road-user comparison

| Road-user group | Casualties | KSI | KSI share | KSI contribution |
|---|---:|---:|---:|---:|
| Car occupants | 205,444 | 32,059 | 15.60% | 37.90% |
| Pedestrians | 58,417 | 18,226 | 31.20% | 21.55% |
| Motorcyclists | 48,385 | 16,951 | 35.03% | 20.04% |
| Cyclists | 45,590 | 11,689 | 25.64% | 13.82% |
| Goods vehicle occupants | 13,395 | 2,182 | 16.29% | 2.58% |
| Personal powered transporters | 3,463 | 1,117 | 32.26% | 1.32% |
| Bus, coach and minibus occupants | 7,274 | 1,059 | 14.56% | 1.25% |
| Taxi / private hire occupants | 4,619 | 518 | 11.21% | 0.61% |
| Other or unknown | 1,316 | 416 | 31.61% | 0.49% |
| Mobility scooter riders | 804 | 226 | 28.11% | 0.27% |
| Other specified road users | 425 | 149 | 35.06% | 0.18% |
| Total | 389,132 | 84,592 | 21.74% | 100.00% |

Individual rounded contribution percentages may not sum to exactly 100%.

### 7.3 Annual comparison

| Year | Casualties | KSI casualties | KSI share |
|---|---:|---:|---:|
| 2023 | 132,977 | 27,654 | 20.80% |
| 2024 | 128,272 | 27,642 | 21.55% |
| 2025 | 127,883 | 29,296 | 22.91% |

### 7.4 Interpretation

Car occupants account for the largest absolute recorded KSI burden, contributing 37.90% of all recorded KSI casualties.

Motorcyclists account for 20.04% of recorded KSI casualties and have a higher within-group KSI share of 35.03%, compared with 15.60% for car occupants.

Other specified road users have a recorded KSI share of 35.06%, but this is based on only 425 recorded casualties and requires cautious interpretation.

These results demonstrate why absolute burden, within-group severity composition and contribution to overall KSI must be evaluated separately.

## 8. Classification and methodological limitations

The established revised 11-group classification remains unchanged.

- Code 23 represents electric motorcycle riders or passengers.
- Code 33 represents personal powered transporters.
- Code 90 remains separately classified according to the established historical/other vehicle interpretation and is not treated as equivalent to code 33.

Original numerical casualty-type codes remain preserved.

The dashboard describes recorded casualties and recorded severity, not exposure-adjusted risk. Traffic exposure, journey frequency and distance travelled are not available within the current analytical scope.

Higher KSI shares do not independently establish greater road-user risk.

Small-group percentages, reporting differences and severity-recording practices require cautious interpretation.

The analytical interpretation panel describes the fixed 2023–2025 baseline and is explicitly distinguished from dynamically filtered visuals.

## 9. Visual interactions

Both the Year and Road-user group slicers filter all five analytical visuals.

Analytical visuals are prevented from unintentionally filtering one another.

Slicer interactions are configured to maintain independent selection controls.

The road-user group filter does not reverse-filter the collision fact table. Existing single-direction relationship behaviour is preserved.

Page 1 functionality remains unchanged.

## 10. Functional validation

| Validation check | Result |
|---|---|
| Full-period numerical controls | PASS |
| Individual year selections | PASS |
| Individual road-user group selection | PASS |
| Combined year and road-user group selection | PASS |
| Within-group KSI share denominator | PASS |
| All-group KSI contribution denominator | PASS |
| Matrix grand totals | PASS |
| Count and percentage formatting | PASS |
| All 11 road-user groups visible | PASS |
| Consistent chart and matrix sorting | PASS |
| Annual comparison filtering | PASS |
| Essential visual interactions | PASS |
| Default report state restored | PASS |
| Executive Overview preservation | PASS |

Representative combined-filter control:

| Metric | Motorcyclists, 2025 |
|---|---:|
| Casualties | 15,447 |
| KSI casualties | 6,002 |
| KSI share | 38.86% |
| KSI contribution | 20.49% |

Validation results are based on user-confirmed execution of the consolidated Power BI functional checks against established project controls.

The complete H6 measure reconciliation was not repeated because no underlying measure or semantic model changes were required.

## 11. Version control and deliverables

The Power BI report is maintained at:

`outputs/phase_h/road_safety_dashboard.pbix`

The existing Git exclusion policy is retained for generated PBIX artifacts.

This implementation document is tracked in Git.

No credentials, raw datasets or unnecessary generated files are included.

## 12. Completion

Phase H9 implementation and functional validation are complete.

The next phase is H10 — Geography and Recurrence, which will begin separately.