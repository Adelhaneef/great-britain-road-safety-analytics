# Phase H3 — Power BI Data Import and Source Verification

## 1. Project context

- Project: Great Britain Road Safety Analytics
- Study period: 2023–2025
- Source: Department for Transport STATS19
- Database: MySQL 8.0.46
- Database schema: road_analysis
- Previous phase: H2 — MySQL Reporting Layer
- H2 baseline commit: 52d59b5
- Implementation and technical validation: completed
- H3 documentation and Git commit: pending final verification

## 2. Objective

Import the five validated MySQL reporting views into Power BI Desktop and establish a reliable reporting baseline before implementing the semantic model.

The phase verifies:

- Restricted database connectivity.
- Source and reporting-table identity.
- Imported row counts and column names.
- Data type compatibility.
- Numerical consistency with previously validated results.
- Successful and repeatable data refresh.
- Safe credential handling and artifact storage.

No dashboard visuals, permanent analytical measures or manually configured model relationships were implemented during H3.

## 3. Environment and connectivity

| Component | Configuration |
|---|---|
| Operating system | Windows |
| Available RAM | 16 GB |
| Reporting application | Power BI Desktop |
| Database server | MySQL 8.0.46 |
| Connector | MySQL Connector/NET 26.10.0 |
| Registered provider | MySql.Data.MySqlClient |
| Server address | 127.0.0.1 |
| Database | road_analysis |
| Authentication | Database authentication |
| Reporting account | road_pbi_reader |
| Storage mode | Import |

The exact Power BI Desktop version was not recorded during this phase.

The native MySQL connector initially failed because its required Connector/NET provider was unavailable or unregistered.

MySQL Connector/NET 26.10.0 was installed. Provider registration was verified using Windows PowerShell, and the native Power BI MySQL connection dialog subsequently opened successfully.

No MySQL Server or analytical database reinstallation was necessary.

## 4. Reporting security

Power BI connects using the dedicated restricted account:

`road_pbi_reader@127.0.0.1`

The account has SELECT permissions on the five reporting views.

The reporting account does not require administrative or write privileges.

The restricted connection identity, permissions and reporting-view inventory were inspected before import.

Connection credentials are managed through Power BI's data source credential settings. No passwords are intentionally embedded in Power Query M code, DAX validation scripts or repository documentation.

The Power Query credential and source inspections were confirmed by the user.

## 5. Imported reporting tables

| MySQL reporting view | Power BI table | Rows | Columns |
|---|---|---:|---:|
| vw_pbi_collisions | FactCollisions | 306710 | 18 |
| vw_pbi_casualties | FactCasualties | 389132 | 8 |
| vw_pbi_district_recurrence | DistrictRecurrence | 353 | 13 |
| vw_pbi_investigation_shortlist | InvestigationShortlist | 10 | 22 |
| vw_pbi_investigation_annual | InvestigationAnnual | 30 | 5 |
| Total | | 696235 | 66 |

The combined row count is an import reconciliation control rather than a road-safety metric.

The original reporting grains are preserved:

- FactCollisions: one row per recorded collision.
- FactCasualties: one row per recorded casualty.
- DistrictRecurrence: one row per recorded district identifier.
- InvestigationShortlist: one row per investigation candidate.
- InvestigationAnnual: one row per candidate-year.

The five views were imported in two controlled batches.

The first batch contained the collision and casualty reporting views. The second contained the three aggregated reporting views.

No raw, staging, analytical base or reference tables were imported directly.

## 6. Power Query transformations

The MySQL reporting layer already implements the required data preparation and classification logic.

Power Query transformations were therefore deliberately limited to query renaming and necessary data type conversions.

The original reporting column names were retained.

The five final query names match the reporting architecture established during H1 and H2.

### 6.1 Whole-number corrections

MySQL returns certain aggregated count fields as DECIMAL with zero decimal places. Power BI initially interpreted 13 of these fields as decimal numbers.

These fields were converted to Whole Number using Power Query.

| Table | Converted columns |
|---|---|
| DistrictRecurrence | ksi_2023, ksi_2024, ksi_2025, total_casualties, total_collisions, total_ksi, years_in_top_20 |
| InvestigationAnnual | ksi_casualties |
| InvestigationShortlist | total_casualties, ksi_casualties, missing_coordinates, outside_approximate_bounds, heathrow_records |

Total intentional type conversions: 13.

Both investigation tables retain ksi_share as Decimal Number.

The original MySQL ksi_share type is DECIMAL(18,10). Fixed Decimal Number was avoided because its four-decimal-place scale would unnecessarily reduce the available precision.

Percentage formatting will be applied during the reporting implementation rather than modifying the underlying fractions.

No additional record filtering, deduplication, null replacement, aggregation or table merging was introduced.

### 6.2 Final schema inventory

| Power BI data type | Columns |
|---|---:|
| Integer | 37 |
| Text | 26 |
| Number | 2 |
| Date | 1 |
| Total | 66 |

All 66 reporting column names and intended data types were reconciled against the MySQL source metadata.

No missing or unexpected reporting columns remained.

## 7. Model configuration

The semantic model is intentionally unconfigured at this stage.

The following automatic settings were disabled under the current Power BI file:

- Import relationships from data sources on first load.
- Update or delete relationships when refreshing data.
- Autodetect new relationships after data is loaded.
- Auto date/time.

Initial model metadata inspection identified two automatically generated date-related tables.

The Auto date/time configuration was corrected, and subsequent metadata inspection confirmed that these additional date tables were no longer present.

The five imported reporting tables remain disconnected, according to the confirmed model inspection.

DimDate and the planned relationships will be implemented during H4.

## 8. Numerical reconciliation

DAX Query view was used to query the imported semantic model directly.

The validation queries do not create permanent tables, calculated columns or measures.

### 8.1 Executive controls

| Year | Collisions | Casualties | KSI casualties | KSI share |
|---|---:|---:|---:|---:|
| 2023 | 104258 | 132977 | 27654 | 20.80% |
| 2024 | 100927 | 128272 | 27642 | 21.55% |
| 2025 | 101525 | 127883 | 29296 | 22.91% |
| Total | 306710 | 389132 | 84592 | 21.74% |

### 8.2 Severity controls

| Severity | Collisions | Casualties |
|---|---:|---:|
| Fatal | 4477 | 4764 |
| Serious | 72196 | 79828 |
| Slight | 230037 | 304540 |
| Total | 306710 | 389132 |

The annual collision and casualty severity distributions were also reconciled.

KSI is defined as recorded casualty severity codes 1 and 2.

Collision and casualty calculations were performed separately at their respective grains to prevent count inflation.

### 8.3 Geographic recurrence controls

| Metric | Expected result |
|---|---:|
| District records | 353 |
| Total district collisions | 306710 |
| Total district casualties | 389132 |
| Total district KSI | 84592 |
| District KSI 2023 | 27654 |
| District KSI 2024 | 27642 |
| District KSI 2025 | 29296 |
| Districts in annual top 20 for three years | 16 |
| Districts in annual top 20 for two years | 4 |
| Districts in annual top 20 for one year | 4 |
| Districts never in annual top 20 | 329 |

District recurrence describes recorded administrative district identifiers, not road-segment or coordinate-level collision recurrence.

### 8.4 Investigation controls

| Metric | Expected result |
|---|---:|
| Shortlist candidates | 10 |
| Shortlist collisions | 227536 |
| Shortlist casualties | 288799 |
| Shortlist KSI casualties | 65619 |
| Missing coordinate pairs | 11 |
| Outside approximate coordinate bounds | 0 |
| Heathrow-coded collisions | 34 |
| Investigation annual records | 30 |
| Investigation annual casualties | 288799 |
| Investigation annual KSI casualties | 65619 |

The original Phase F investigation screening methodology remains unchanged.

### 8.5 Validation results

| Validation area | Result |
|---|---|
| Source schema inventory | PASS |
| Reporting column names | 66/66 PASS |
| Reporting data types after corrections | 66/66 PASS |
| Annual executive reconciliation | User-confirmed PASS |
| Automated reporting reconciliation | User-confirmed 24/24 PASS |
| Post-refresh regression checks | User-confirmed 9/9 PASS |

The final schema metadata was directly reviewed against the supplied MySQL metadata.

Numerical execution results were confirmed by the user against the established reference controls. Complete numerical result grids were not separately captured for independent review during H3.

The revised 11-group road-user classification remains SQL-validated. It is not claimed to have been independently validated by the earlier Phase G Excel workbook.

## 9. Refresh verification

A full Power BI refresh was executed against the five MySQL reporting views.

The refresh completed successfully, according to the user confirmation.

All nine subsequent regression checks passed.

The default Power BI command timeout configuration was retained.

No reporting-view modifications, database indexing changes or server configuration changes were required.

The exact initial import and subsequent refresh durations were not recorded.

The earlier H2 MySQL Workbench query timeout did not recur as a reported blocking issue during Power BI import or refresh.

## 10. Issues encountered and resolutions

### 10.1 Missing MySQL Connector/NET

The native Power BI MySQL connector initially failed its software dependency check.

Installing Connector/NET 26.10.0 resolved the issue.

### 10.2 Reporting table names

Three aggregated tables initially retained schema-qualified source names.

These were renamed to match the established reporting contracts.

### 10.3 Automatically generated date tables

Two hidden date-related tables were identified during metadata inspection.

Disabling Auto date/time under the current file removed these tables.

### 10.4 Aggregated count data types

Thirteen count columns were initially interpreted as decimal numbers.

These were converted to Whole Number in Power Query.

The final schema and aggregate numerical controls were subsequently reconciled.

None of these issues required changes to the validated MySQL reporting layer.

## 11. Report artifact and Git policy

Report location:

`outputs/phase_h/road_safety_dashboard.pbix`

Observed file size: 8,540,323 bytes (approximately 8.54 MB).

Observed file modification timestamp: 7 December 2026, 17:09:25 local time.

The existing outputs/* rule in .gitignore excludes the PBIX from version control.

This policy is retained during development.

The final report distribution strategy will be reviewed during portfolio preparation.

No database credentials or unnecessary generated binary files should be committed.

## 12. Reusable validation scripts

The following files preserve the H3 validation queries:

- dax/phase_h3/schema_validation.dax
- dax/phase_h3/executive_reconciliation.dax
- dax/phase_h3/reporting_reconciliation.dax
- dax/phase_h3/refresh_regression.dax

These scripts provide a reproducible baseline for detecting regressions during subsequent Power BI development.

They are intended for execution in Power BI DAX Query view.

## 13. Reproduction procedure

1. Reproduce the validated analytical database and H2 reporting layer using the existing project instructions.
2. Ensure that MySQL Server is running.
3. Install Power BI Desktop and a compatible MySQL Connector/NET provider.
4. Connect to road_analysis using the restricted reporting account.
5. Import only the five approved reporting views.
6. Rename the imported queries according to the reporting-table inventory.
7. Disable automatic relationships and Auto date/time.
8. Apply the 13 documented whole-number conversions.
9. Preserve both ksi_share columns as Decimal Number.
10. Load the data in Import mode.
11. Execute the schema and numerical validation queries.
12. Perform a full refresh.
13. Execute the post-refresh regression checks.
14. Save the PBIX to the designated project output directory.

A complete clean-environment reproduction was not independently performed during this phase.

## 14. Validation scope and analytical limitations

H3 establishes consistency of the imported reporting structure and the tested numerical controls.

The checks do not independently establish record-by-record equality across every imported field.

They also do not validate future relationships, filter propagation, permanent measures, dashboard interactions or every possible percentage calculation.

Detailed semantic-model and measure reconciliation will occur during subsequent phases.

The existing STATS19 limitations remain applicable:

- Recorded collisions do not represent every actual collision.
- KSI reflects recorded casualty severity.
- KSI share is not an exposure-adjusted risk measure.
- Suitable exposure denominators are unavailable.
- Historical district boundary harmonisation has not been performed.
- Reporting and severity-classification differences may affect comparisons.
- Descriptive associations do not establish causation.
- Investigation priorities are not definitive rankings of individual road-user risk.

## 15. Completion assessment

The technical requirements for Phase H3 have been satisfied.

The Power BI reporting baseline contains five imported reporting tables, 696235 combined records and 66 validated reporting columns.

The established numerical controls and post-refresh checks passed according to the confirmed execution results.

The existing MySQL reporting layer remains unchanged.

Final H3 completion requires verification and successful Git commit of the implementation documentation and reusable validation scripts.

Next phase: H4 — Power BI Semantic Data Model.