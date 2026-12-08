# Phase H5 — Reusable DAX Measures

## Objective

Implement reusable analytical measures for the four planned Power BI dashboard pages while preserving the validated H4 semantic model.

## Implementation inventory

| Batch | Source file | Measures |
|---|---|---:|
| H5.1 | dax/phase_h5/01_core_counts.dax | 9 |
| H5.2–H5.3 | dax/phase_h5/02_composition_time_intelligence.dax | 15 |
| H5.4 | dax/phase_h5/03_investigation_evidence.dax | 19 |
| Total | | 43 |

Measures were created through DAX Query View and permanently added using Update model with changes.

The six-table semantic model and three active single-direction relationships remain unchanged.

## Analytical definitions

- Total collisions: distinct recorded collision identifiers.
- Total casualties: individual recorded casualty rows.
- Severity counts: recorded severity codes 1, 2 and 3.
- KSI casualties: recorded fatal and serious casualties, represented by severity codes 1 and 2.
- KSI share: KSI casualties divided by all recorded casualties in the applicable nonseverity context.
- Casualty severity share: casualties in the current severity context divided by casualties across all severity categories.
- Contribution to KSI: selected road-user group's KSI divided by KSI across all road-user groups in the applicable context.
- Average daily collisions: recorded collisions divided by selected calendar days.
- YoY change: relative change from the preceding calendar year.
- Percentage-point change: absolute difference between percentage values.
- Shortlist KSI coverage: full shortlist KSI divided by overall study-period KSI.

## Filter behaviour

KEEPFILTERS preserves existing severity selections when calculating severity-specific counts.

REMOVEFILTERS clears casualty severity code and label filters when calculating KSI composition.

Road-user contribution removes road-user group and individual casualty-type filters from its denominator.

Collision-level filters propagate to associated casualties through the established relationship. Casualty-only filters do not reverse-filter collision records.

YoY comparisons are restricted to complete individual calendar years with an available prior year. Comparisons for 2023, partial years and multi-year totals return blank.

Calendar-day denominators remain independent of road-context filters.

## Investigation evidence

The original Phase F screening methodology remains unchanged.

Fixed shortlist measures ignore ordinary report filters and candidate selections.

Candidate-specific measures respond to the investigation candidate selection.

Aggregate candidate shares are recalculated from summed counts rather than averaging stored percentages.

Candidate 2023–2025 percentage-point comparisons preserve the Phase F convention of subtracting rounded two-decimal percentage values.

Interpretation measures avoid combining narratives from multiple candidates.

## Error resolution

The initial time-intelligence script used PreviousYear as a variable name, conflicting with the DAX PREVIOUSYEAR function.

The variable was renamed PrevYearValue. The corrected script executed successfully according to user confirmation.

## Analytical limitations

- Counts represent recorded STATS19 collisions and casualties.
- KSI share describes recorded severity composition, not exposure-adjusted risk.
- No suitable traffic exposure denominator is available.
- Calendar-day normalisation does not measure individual road-user risk.
- Descriptive associations do not establish causation.
- Three annual observations do not establish a long-term trend.
- Investigation priorities indicate areas for further examination rather than proven causes.

## Report artifact

outputs/phase_h/road_safety_dashboard.pbix

The existing Git exclusion policy for generated output files remains unchanged.

## Validation status

The three implementation batches were executed and their initial aggregate results were confirmed by the user.

Comprehensive numerical reconciliation, filter-context testing and annual comparisons are reserved for Phase H6.

Dashboard construction must not begin until H6 reconciliation is complete.

## Next phase

H6 — Measure Reconciliation.