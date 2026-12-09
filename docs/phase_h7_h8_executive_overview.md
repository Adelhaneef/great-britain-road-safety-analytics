
# Phase H7–H8 — Dashboard Design and Executive Overview

## 1. Objective

Establish a reusable Power BI design system and implement the
Executive Overview page for the Great Britain Road Safety
Analytics project, covering 2023–2025.

The page answers:

How did recorded collision and casualty burden and severity
composition change across Great Britain between 2023 and 2025?

## 2. Technical baseline

The implementation preserves the previously validated:

- Five MySQL reporting views.
- Six-table Power BI semantic model.
- Three active single-direction relationships.
- 43 permanent DAX measures.
- H6 numerical reconciliation results.

No additional data sources, SQL views, relationships or DAX
calculations were required.

## 3. H7 — Dashboard design system

### Reusable theme

Theme file:

`powerbi/themes/road_safety_theme.json`

The theme provides reusable colours and typography.
Visual-specific formatting is configured within Power BI.

### Design standards

| Property | Standard |
|---|---|
| Canvas dimensions | 1440 × 900 px |
| Outer margins | 24 px |
| Standard visual spacing | 16 px |
| Font family | Segoe UI |
| Page title | 28 pt |
| Visual titles | 14 pt |
| KPI values | Approximately 32 pt |
| Matrix and chart labels | 10–11 pt |
| Visual backgrounds | White |
| Visual borders | Light grey |
| Shadows | Disabled |

Minor adjustments are permitted where necessary for readability.

### Colour palette

| Purpose | Hex |
|---|---|
| Primary navy | #163E56 |
| Secondary series teal | #34858D |
| Canvas background | #F5F7FA |
| Visual background | #FFFFFF |
| Primary text | #243447 |
| Secondary text | #64748B |
| Borders and gridlines | #E2E8F0 |
| Fatal severity | #B73E45 |
| Serious severity | #D99A38 |
| Slight severity | #799DB3 |
| KSI share emphasis | #946114 |

Severity colours must remain consistent across all report pages.

### Number formatting

- UK number-formatting locale.
- Whole-number counts with thousands separators.
- Exact KPI values without K/M abbreviations.
- Shares and YoY changes displayed to two decimal places.
- Percentage-point changes distinguished from percentage growth.
- Undefined comparisons displayed as blank.

### Reusable visual components

- Page header and study-period subtitle.
- Button slicer with rounded year-selection tiles.
- Consistently formatted KPI cards.
- White chart and matrix containers.
- Navy matrix headers and highlighted total rows.
- Amber-accent analytical interpretation panel.
- Compact source and methodology footer.

The interpretation panel uses layered shapes to accommodate
Power BI's minimum rectangle width.

## 4. H8 — Executive Overview

Page name:

`01 | Executive Overview`

### Implemented visuals

| Visual | Analytical purpose |
|---|---|
| Year button slicer | Select study years using DimDate |
| Total Collisions card | Recorded collision burden |
| Total Casualties card | Recorded casualty burden |
| Fatal Casualties card | Recorded fatal casualty count |
| KSI Casualties card | Recorded killed or seriously injured count |
| KSI Share card | KSI proportion of recorded casualties |
| Annual line chart | Compare collision and casualty counts |
| 100% stacked column chart | Compare annual severity composition |
| Annual reconciliation matrix | Compare exact counts, shares and YoY changes |
| Interpretation panel | Communicate the principal finding |
| Source footer | Establish provenance and analytical limitations |

All analytical visuals use existing explicit DAX measures.

The line chart uses a shared zero-based count axis.
The severity composition chart preserves the actual proportions
of fatal, serious and slight casualties.

The annual matrix includes count measures, KSI share,
three YoY count comparisons and KSI share change in
percentage points.

## 5. Visual interactions

The year slicer filters all eight analytical visuals.

The annual trend chart, severity chart and matrix do not
cross-filter other analytical visuals.

This preserves predictable executive-level comparisons and
prevents casualty-severity selections from unintentionally
altering collision-level KPIs.

The static interpretation describes the full study period
and is explicitly labelled accordingly.

The default report state includes all three study years.

## 6. Numerical controls

| Year | Collisions | Casualties | Fatal | KSI | KSI share |
|---|---:|---:|---:|---:|---:|
| 2023 | 104258 | 132977 | 1624 | 27654 | 20.80% |
| 2024 | 100927 | 128272 | 1602 | 27642 | 21.55% |
| 2025 | 101525 | 127883 | 1538 | 29296 | 22.91% |
| Total | 306710 | 389132 | 4764 | 84592 | 21.74% |

These controls originate from the previously reconciled
project dataset and DAX measures.

The total KSI share is calculated from combined casualty
counts rather than averaging the annual percentages.

## 7. Principal analytical finding

Recorded casualties declined from 132,977 in 2023 to
127,883 in 2025.

However, recorded KSI casualties increased by 5.98%
in 2025 compared with 2024.

KSI share increased from 20.80% in 2023 to 22.91% in 2025.

This indicates a change in recorded casualty severity
composition despite declining overall casualty counts.

The results do not establish an increase in exposure-adjusted
risk or identify the causes of these changes.

## 8. Validation results

| Validation area | Result |
|---|---|
| Full-period KPI values | PASS |
| Individual year KPI values | PASS — user confirmed |
| Year slicer propagation | PASS — user confirmed |
| Cross-visual interaction controls | PASS — user confirmed |
| Annual matrix numerical controls | PASS |
| Count and percentage formatting | PASS |
| Severity colour consistency | PASS |
| Visual alignment and readability | PASS |
| Source and interpretation notes | PASS |
| Full-period default state | PASS — user confirmed |
| PBIX saved | User confirmed |

The final dashboard screenshot was reviewed for visual
presentation and displayed numerical controls.

Interactive behaviour was confirmed by the report developer.

H6 measure reconciliation was not repeated unnecessarily.

## 9. Implementation issues and resolutions

- Standard tile slicer formatting was insufficient for the
  intended design. Replaced with the Button slicer.
- KPI abbreviations were replaced with exact counts.
- Inconsistent thousands separators were corrected.
- UK number formatting was established.
- Matrix column widths, alignment and row spacing were adjusted.
- A layered-shape workaround produced a thinner amber accent
  for the interpretation panel.

These changes concern report presentation rather than
underlying analytical calculations.

## 10. Analytical limitations

- STATS19 describes recorded police-reported personal injury
  collisions and associated casualties.
- KSI uses recorded casualty severity.
- KSI share is not an exposure-adjusted risk measure.
- Reporting and severity-classification differences may
  affect comparisons between years.
- Descriptive trends do not establish causation.

## 11. Artifacts and version control

Reusable theme:

`powerbi/themes/road_safety_theme.json`

Implementation documentation:

`docs/phase_h7_h8_executive_overview.md`

Power BI report:

`outputs/phase_h/road_safety_dashboard.pbix`

The PBIX remains excluded from Git under the existing
repository policy and requires separate backup.

No credentials or unnecessary generated files are committed.

## 12. Completion assessment

H7 dashboard design standards have been implemented.

H8 Executive Overview has been constructed, formatted and
validated through visual review and user-confirmed
functional checks.

Final phase closure requires verification of the local
artifacts and successful Git commit.

Next phase: H9 — Severity and Road Users.
