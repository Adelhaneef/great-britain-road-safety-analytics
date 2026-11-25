# Phase G — Independent Excel Validation

## 1. Objective

Independently reproduce and validate key analytical results from the Great Britain Road Safety Analytics Project using Microsoft Excel.

The validation was designed to provide an alternative computational route that does not depend on Python-prepared datasets or MySQL analytical tables as Excel source inputs.

## 2. Data Sources

The validation used the original Department for Transport STATS19 collision and casualty CSV files for 2023–2025.

Official source:

https://www.gov.uk/government/statistical-data-sets/road-safety-open-data

| Dataset | Year | Source records |
|---|---:|---:|
| Collisions | 2023 | 104,258 |
| Collisions | 2024 | 100,927 |
| Collisions | 2025 | 101,525 |
| Casualties | 2023 | 132,977 |
| Casualties | 2024 | 128,272 |
| Casualties | 2025 | 127,883 |
| Total | | 695,842 |

Collision and casualty records were maintained as separate analytical entities to preserve their respective data grains.

## 3. Validation Methodology

The independent validation workflow consisted of:

1. Importing the six original CSV files through Excel Power Query.
2. Retaining only the columns required for validation.
3. Explicitly assigning identifier and category data types.
4. Loading the queries into the Excel Data Model.
5. Adding a constant row-count flag of 1 to each imported record.
6. Creating a composite casualty key using collision_index and casualty_reference.
7. Building PivotTables for row counts, severity distributions, casualty-type distributions and first-road-class distributions.
8. Testing key completeness, within-year uniqueness and severity category validity.
9. Comparing independent Excel results against MySQL analytical results.
10. Documenting source-data observations and validation limitations.

No intentional record filtering, duplicate removal or source-category recoding was performed in Excel.

MySQL was used as a comparison system, not as an input source for Excel calculations.

## 4. Validation Rules

- Record counts must match exactly.
- Percentages must agree to two decimal places.
- Collision identifiers must be nonblank and unique within each study year.
- Casualty composite keys must be nonblank and unique within each study year.
- Valid severity codes are 1, 2 and 3.
- Collision and casualty denominators must remain separate.
- Unexpected category codes must be preserved and investigated.
- Numerical results must not be altered to force reconciliation.

## 5. Row-Count Reconciliation

| Dataset | Year | Excel | MySQL | Difference | Status |
|---|---:|---:|---:|---:|---|
| Collisions | 2023 | 104,258 | 104,258 | 0 | PASS |
| Collisions | 2024 | 100,927 | 100,927 | 0 | PASS |
| Collisions | 2025 | 101,525 | 101,525 | 0 | PASS |
| Casualties | 2023 | 132,977 | 132,977 | 0 | PASS |
| Casualties | 2024 | 128,272 | 128,272 | 0 | PASS |
| Casualties | 2025 | 127,883 | 127,883 | 0 | PASS |

Total collision records: 306,710.

Total casualty records: 389,132.

All six annual row-count comparisons passed.

## 6. Severity Reconciliation

### Collision Severity

| Severity | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Fatal | 1,522 | 1,502 | 1,453 |
| Serious | 23,438 | 23,567 | 25,191 |
| Slight | 79,298 | 75,858 | 74,881 |
| Total | 104,258 | 100,927 | 101,525 |

### Casualty Severity

| Severity | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Fatal | 1,624 | 1,602 | 1,538 |
| Serious | 26,030 | 26,040 | 27,758 |
| Slight | 105,323 | 100,630 | 98,587 |
| Total | 132,977 | 128,272 | 127,883 |

All 18 severity counts matched exactly between Excel and MySQL.

All 18 severity percentages matched to two decimal places.

Percentages were also calculated directly in MySQL to independently verify the percentage calculations performed in Excel.

## 7. Road-User Validation

Complete annual casualty-type PivotTables were created for all three study years.

The annual totals were reconciled against MySQL.

Detailed category-level reconciliation focused on casualty_type codes 23, 33 and 90 because of previously identified classification and documentation concerns.

| Code | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| 23 | 275 | 357 | 481 |
| 33 | 1,117 | 1,119 | 1,227 |
| 90 | 414 | 535 | 305 |

All nine selected category counts and percentages matched between Excel and MySQL.

Full category-by-category reconciliation of every casualty-type code was not performed.

## 8. Road-Class Validation

Collision distributions by first_road_class were independently calculated in Excel and MySQL.

| Year | Categories checked | Count mismatches | Percentage mismatches | Status |
|---|---:|---:|---:|---|
| 2023 | 6 | 0 | 0 | PASS |
| 2024 | 6 | 0 | 0 | PASS |
| 2025 | 7 | 0 | 0 | PASS |
| Total | 19 | 0 | 0 | PASS |

All 19 category counts and percentages reconciled successfully.

Six collision records in 2025 contained first_road_class code -1, representing 0.01% of recorded collisions in that year.

These records were retained. Both validation systems reproduced the same result.

## 9. Independent Data-Quality Checks

| Check | Annual checks | Result |
|---|---:|---|
| Collision key completeness and within-year uniqueness | 3 | PASS |
| Casualty composite key completeness and within-year uniqueness | 3 | PASS |
| Collision severity category validity | 3 | PASS |
| Casualty severity category validity | 3 | PASS |
| Total | 12 | PASS |

No blank keys, duplicate key excess or invalid severity records were detected within the tested scope.

## 10. Source Documentation Issues

The DfT data guide used during the project contained two descriptions associated with casualty_type code 23.

Supporting STATS20 documentation distinguishes code 23, electric motorcycle rider or passenger, from code 33, personal powered transporter.

The project retained the original numeric codes and documented the classification ambiguity instead of modifying source records.

Historical classification changes and the interpretation of code 90 require caution when comparing road-user categories across years.

The relevant issue is documented in the Excel Findings_Caveats worksheet and earlier project documentation.

## 11. Final Reconciliation Summary

| Validation area | Category comparisons | Count mismatches | Percentage mismatches |
|---|---:|---:|---:|
| Collision severity | 9 | 0 | 0 |
| Casualty severity | 9 | 0 | 0 |
| Selected casualty-type codes | 9 | 0 | 0 |
| First road class | 19 | 0 | 0 |
| Total | 46 | 0 | 0 |

Summary:

- Six annual row-count comparisons passed.
- Forty-six category-level count comparisons passed.
- Forty-six category-level percentage comparisons passed.
- Twelve independent data-quality checks passed.
- No unresolved numerical mismatches were identified within the tested metrics.

## 12. Validation Limitations

The independent Excel validation does not establish that every analytical metric or transformation in the project is correct.

The following limitations apply:

- Full casualty-type category-by-category reconciliation was not performed.
- Key uniqueness was independently tested within individual study years rather than across the combined dataset.
- Collision-casualty referential integrity was validated during earlier Python and MySQL phases but was not independently repeated in Excel.
- Individual rounded percentages may not sum to exactly 100%.
- Recorded collisions and casualties are not exposure-adjusted measures of road-user risk.
- Descriptive patterns cannot establish causation.
- Classification changes and source-documentation inconsistencies may affect cross-year interpretation.

The independent validation results should be interpreted alongside the broader project data-quality and methodology documentation.

## 13. Validation Artifacts

Excel workbook:

`outputs/phase_g/road_safety_excel_validation.xlsx`

Reconciliation SQL script:

`sql/phase_g_excel_reconciliation.sql`

The Excel workbook contains the following worksheets:

- Source_Log
- Schema
- Row_Counts
- Quality_Checks
- SQL_Reconciliation
- Metric_Definitions
- Pivot_Exploration
- Findings_Caveats

The workbook retains Power Query connections and independent Data Model calculations.

Refreshing the workbook on another computer may require updating its source CSV file paths.

## 14. Conclusion

The independent Excel validation successfully reproduced the selected key analytical results for the 2023–2025 study period.

All performed reconciliation and data-quality checks passed within the documented scope.

The results provide additional confidence in the Python and MySQL analytical pipeline and support progression to Power BI dashboard development.

**Validation status: PASS WITH DOCUMENTED SCOPE LIMITATIONS**

**Validation date: 25 November 2026**
