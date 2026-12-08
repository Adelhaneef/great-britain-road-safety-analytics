# Phase H6 — Measure Reconciliation

## 1. Objective

Validate the permanent DAX measures implemented during Phase H5 against previously established SQL, Python and applicable Excel reconciliation controls.

H5 baseline commit: `7584350`.

## 2. Validation methodology

The consolidated reconciliation script was executed in Power BI DAX Query View against the existing permanent measures.

Script:

`dax/phase_h6/phase_h6_measure_reconciliation.dax`

The validation uses established numerical controls and representative filter combinations.

No temporary measure definitions, additional model tables, relationship changes or MySQL modifications were required.

## 3. Validation results

| Validation category | Result |
|---|---|
| Executive totals and annual measures | PASS |
| Road-user groups and annual breakdowns | PASS |
| Severity filters and denominator behaviour | PASS |
| Calendar and year-over-year calculations | PASS |
| Temporal, road and geographic context | PASS |
| Fixed investigation evidence | PASS |
| Candidate-specific and annual evidence | PASS |

All reconciliation checks were confirmed to pass by the user. The complete execution result grid was not independently captured for review.

No measure corrections were reported during H6.

## 4. Analytical safeguards

The reconciliation confirms the tested behaviour of:

- Separate collision and casualty aggregation grains.
- Severity-specific count measures.
- KSI share denominators under severity filtering.
- Road-user contribution to overall KSI burden.
- Calendar-day normalisation.
- Annual year-over-year comparisons.
- Fixed full-period investigation evidence.
- Candidate-specific counts and weighted shares.
- Historical Phase F percentage-point comparisons.

## 5. Limitations

Successful reconciliation demonstrates consistency with the established analytical controls under the tested contexts.

It does not establish source-data completeness, causal relationships or exposure-adjusted road-user risk.

The revised road-user grouping is reconciled against SQL controls and is not claimed to have been independently validated by the earlier Phase G Excel workbook.

Final visual interactions, navigation, slicers and presentation behaviour will require testing after dashboard construction.

## 6. Completion assessment

The H6 measure reconciliation requirements have been satisfied according to the confirmed execution results.

The six-table semantic model, three active single-direction relationships and 43 permanent DAX measures remain unchanged.

The analytical model is ready for dashboard construction.

Next phase: H7 — Dashboard Theme and Design.