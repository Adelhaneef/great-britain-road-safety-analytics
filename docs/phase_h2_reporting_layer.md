
# Phase H2 — MySQL Reporting Layer

## 1. Project context

- Project: Great Britain Road Safety Analytics
- Study period: 2023–2025
- Data source: Department for Transport STATS19
- Database: MySQL 8.0.46
- Database schema: road_analysis
- Previous phase: H1 — Power BI reporting design and dashboard blueprint
- H1 baseline commit: b8a54e8
- Implementation and numerical validation: completed
- Validation evidence: user-confirmed execution results and supplied outputs
- Final H2 Git commit: pending

## 2. Objective

Implement a validated, reproducible and restricted MySQL
reporting layer for consumption by Power BI.

The reporting layer must:

- Preserve the existing analytical and staging tables.
- Retain the original collision and casualty grains.
- Provide consistent descriptive category labels.
- Resolve geographic identifiers using verified reference data.
- Preserve the original Phase F investigation methodology.
- Provide candidate-specific interpretations and annual evidence.
- Support restricted read-only reporting access.
- Reconcile reporting results against established project controls.

The implementation follows the reporting contracts established
in docs/phase_h_dashboard_blueprint.md.

## 3. Reporting architecture

The project follows this data flow:

Official STATS19 source files
    -> Python inspection and preparation
    -> MySQL staging tables
    -> MySQL analytical tables
    -> MySQL reference tables and reporting views
    -> Power BI Import
    -> Power BI semantic model, DAX and dashboards

Excel provides independent validation of selected previously
established analytical results.

The MySQL reporting layer separates analytical storage from
reporting consumption.

No source records were deliberately removed, overwritten or
reclassified during reporting-layer implementation.

## 4. Preserved analytical datasets

| Analytical table | Records | Grain |
|---|---:|---|
| collisions | 306710 | One record per collision |
| casualties | 389132 | One record per casualty |

The original analytical keys remain unchanged:

- Collision key: collision_index
- Casualty key: collision_index and casualty_reference

The casualty-to-collision relationship remains one-to-many
when viewed from the collisions table.

There are no unmatched casualties or collisions without
associated casualties in the validated study dataset.

## 5. Reference tables

### 5.1 Category reference

Table: ref_pbi_category

Implementation:
sql/phase_h2_category_mappings.sql

The table contains 56 mappings across seven category fields.

| Category field | Mappings |
|---|---:|
| collision_severity | 3 |
| casualty_severity | 3 |
| day_of_week | 7 |
| road_type | 6 |
| speed_limit | 7 |
| light_conditions | 6 |
| casualty_type | 24 |
| Total | 56 |

The composite primary key consists of category_field
and category_code.

This allows the same numerical code to have different meanings
in different STATS19 fields without ambiguity.

The reference contains descriptive labels, applicable sorting
values and the revised road-user classification.

All observed source category codes were successfully mapped.

The original numerical codes remain unchanged.

### 5.2 Revised road-user classification

The reporting layer implements the 11 road-user groups
defined during Phase H1.

- Car occupants
- Pedestrians
- Motorcyclists
- Cyclists
- Goods vehicle occupants
- Personal powered transporters
- Bus, coach and minibus occupants
- Taxi / private hire occupants
- Other or unknown
- Mobility scooter riders
- Other specified road users

The classification incorporates the documentation issue
investigated during earlier phases:

- Code 23: Electric motorcycle rider or passenger.
- Code 33: Personal Powered Transporter.
- Code 90: Other vehicle occupant.

Code 23 is included in Motorcyclists.
Code 33 remains a separate Personal powered transporters group.
Code 90 remains in Other or unknown.

Codes 23, 33 and 90 are not merged or treated as interchangeable.

Personal Powered Transporter records are not automatically
assumed to represent only electric scooters.

All 33 annual road-user group combinations were reconciled
against the established H1 SQL controls.

The revised classification is SQL-validated. It is not claimed
to have been independently validated by the earlier Phase G
Excel workbook.

### 5.3 District reference

Table: ref_pbi_district

Generator:
scripts/database/generate_phase_h2_district_lookup.py

Generated SQL:
sql/phase_h2_district_lookup.sql

The official STATS19 data guide contained 423 district
definition rows and 422 distinct district identifiers.

One identical duplicate definition for E09000001
(City of London) was consolidated.

No conflicting duplicate definitions were identified.

The analytical dataset contained 353 distinct recorded
district codes.

The DfT data guide directly covered 351 observed codes.
Two additional definitions were verified using the official
April 2025 ONS local authority district lookup:

- E08000038: Barnsley
- E08000039: Sheffield

The previous Barnsley and Sheffield identifiers were retained:

- E08000016: Barnsley
- E08000019: Sheffield

No historical boundary harmonisation was performed.

The special identifier EHEATHROW was retained using its
official definition, London Airport (Heathrow).

| District coverage measure | Result |
|---|---:|
| Observed district codes | 353 |
| DfT guide matches | 351 |
| Supplemental ONS matches | 2 |
| Unmapped district codes | 0 |
| Mapped collisions | 306710 |
| Mapping coverage | 100% |
| EHEATHROW collision records | 82 |

The reference stores the original code, district name,
display label and source provenance.

Display labels include both the name and recorded code
to distinguish identifiers sharing the same district name.

Reference collation was explicitly aligned with the
analytical database using utf8mb4_0900_ai_ci.

Supplemental source:

https://www.data.gov.uk/dataset/0e3ce653-deb2-4e09-8a7b-742ac02f2fb4/local-authority-district-april-2025-to-lau1-to-itl3-to-itl2-to-itl1-january-2025-lookup-in-the-1

Source verification date: 2026-12-01.

### 5.4 Investigation interpretation reference

Table: ref_pbi_investigation

Reference CSV:
docs/phase_h2_investigation_interpretations.csv

Generator:
scripts/database/generate_phase_h2_investigation_reference.py

Generated SQL:
sql/phase_h2_investigation_reference.sql

The reference contains ten candidate-specific interpretations
derived from the completed Phase F finding cards.

The four interpretation fields are:

- evidence_summary
- investigation_hypothesis
- follow_up_evidence
- data_quality_notes

The candidate identifier and all three original configuration
codes are retained.

The reference generator validates:

- Exact CSV column structure.
- Ten unique candidate identifiers.
- Ten unique configurations.
- Agreement with the original Phase F identities.
- Complete interpretation text.
- Absence of outdated pending-review placeholders.

The original finding cards remain unchanged.

Reporting interpretations incorporate the completed Phase F
audit and subsequent verification of the Heathrow identifier.

Interpretations remain descriptive. Proposed explanations
are hypotheses requiring additional evidence.

## 6. Reporting views

Five MySQL reporting views were implemented.

| View | Columns | Records | Grain |
|---|---:|---:|---|
| vw_pbi_collisions | 18 | 306710 | Collision |
| vw_pbi_casualties | 8 | 389132 | Casualty |
| vw_pbi_district_recurrence | 13 | 353 | Recorded district code |
| vw_pbi_investigation_shortlist | 22 | 10 | Investigation candidate |
| vw_pbi_investigation_annual | 5 | 30 | Candidate-year |

Standard MySQL views store query definitions rather than
additional physical copies of the complete analytical datasets.

### 6.1 Collision reporting view

Implementation:
sql/phase_h2_collision_view.sql

The view provides the required collision attributes,
descriptive category labels and geographic reference names.

Additional transformations include:

- Extracting collision_hour from recorded collision time.
- Constructing readable hourly range labels.
- Providing a numeric speed-limit sorting field.
- Constructing district display labels.

Reference joins use LEFT JOIN to preserve original records.

Unexpected missing reference mappings are exposed rather
than silently removing affected records.

The collision reporting view preserves all 306710 collision
records and their unique identifiers.

### 6.2 Casualty reporting view

Implementation:
sql/phase_h2_casualty_view.sql

The view exposes original casualty identifiers, recorded
severity, casualty type and descriptive reference labels.

It also applies the revised road-user classification.

Collision-level attributes are not duplicated unnecessarily.

Power BI will obtain collision context through the
relationship with the collision reporting table.

The composite casualty key remains unique.

All 389132 casualty records are preserved.

### 6.3 District recurrence reporting view

Implementation:
sql/phase_h2_district_recurrence_view.sql

The view preserves the Phase E5 geographic recurrence
methodology.

Casualties are aggregated to collision grain before joining
to collision attributes.

Districts are ranked separately within each study year
using recorded KSI casualty counts.

The ranking uses ROW_NUMBER with ascending district code
as the deterministic tie-breaker.

Recurrence is defined as the number of study years in which
a district code appeared in the annual top 20.

All 353 observed district codes remain in the reporting view.

| Years in annual top 20 | District codes |
|---|---:|
| 3 | 16 |
| 2 | 4 |
| 1 | 4 |
| 0 | 329 |

Absent district-year combinations remain NULL rather than zero.

The view describes fixed full-period geographic evidence.
Power BI must not dynamically alter these established
rankings through unrelated report filters.

Recurrence does not mean repeated collisions at the same
road segment, junction or coordinate.

### 6.4 Investigation shortlist reporting view

Implementation:
sql/phase_h2_investigation_shortlist_view.sql

The view preserves the Phase F screening methodology,
originally committed in 4cb93b4.

Candidate configurations consist of:

- Road type.
- Posted speed limit.
- Recorded light conditions.

Eligibility requires at least 30 recorded casualties in
each of the three study years.

Eligible configurations are ranked by:

1. Total recorded KSI casualties descending.
2. Total recorded casualties descending.
3. Road type ascending.
4. Speed limit ascending.
5. Light conditions ascending.

The top ten configurations are selected.

Exceptional categories are not silently excluded before
screening.

Candidate ranking is calculated from the analytical data
rather than hardcoded from the interpretation reference.

The interpretation reference is joined using candidate ID
and all three configuration codes.

This prevents an interpretation from being assigned to a
different candidate configuration solely because its rank
has changed.

The identity check does not detect every possible outdated
narrative if numerical results change while candidate
identities remain unchanged.

Interpretations therefore require review following a
material dataset refresh.

The geographic quality metrics preserve the original
approximate coordinate screening bounds:

- Latitude: 49.5 to 61.0
- Longitude: -9.0 to 2.5

These bounds are quality-control checks, not official
geographic boundaries.

| Shortlist metric | Validated result |
|---|---:|
| Candidates | 10 |
| Collisions | 227536 |
| Casualties | 288799 |
| KSI casualties | 65619 |
| Missing coordinate pairs | 11 |
| Outside approximate bounds | 0 |
| Heathrow-coded collisions | 34 |
| Incomplete interpretations | 0 |

All ten candidates reconcile with the original Phase F
configuration codes, counts and geographic quality results.

### 6.5 Investigation annual reporting view

Implementation:
sql/phase_h2_investigation_annual_view.sql

The annual view calculates casualty totals, KSI counts and
KSI shares for the dynamically selected shortlist.

It produces 30 records, representing ten candidates
across three study years.

The candidate selection logic is reused from the shortlist
view rather than implemented a second time.

Annual totals reconcile with the three-year shortlist
totals.

All 30 candidate-year records were checked against
the previously validated Phase F evidence.

## 7. Metric definitions

Recorded collisions:
Count of collision records at collision grain.

Recorded casualties:
Count of individual casualty records.

Fatal casualties:
Casualties with recorded severity code 1.

Serious casualties:
Casualties with recorded severity code 2.

KSI casualties:
Casualties with recorded severity codes 1 or 2.

KSI share:
KSI casualties divided by total recorded casualties
within the applicable reporting context.

The investigation reporting views store KSI share as a
decimal fraction. Power BI must format it as a percentage.

District recurrence:
Number of years a recorded district code appears
in the annual top 20 by recorded KSI casualties.

Investigation recurrence:
Number of years a configuration records at least
30 casualties.

District recurrence and investigation recurrence are
different concepts and must not be confused.

## 8. Numerical validation

The reporting layer was validated during implementation.

Checks included:

- Source and reporting row-count reconciliation.
- Collision and casualty key integrity.
- Category and geographic mapping completeness.
- Record-level preservation of original attributes.
- Annual severity reconciliation.
- Temporal and road-context distributions.
- Revised road-user group reconciliation.
- Collision-to-casualty relationship completeness.
- District-level ranking and numerical reconciliation.
- Candidate identity and eligibility checks.
- Investigation annual and three-year reconciliation.
- Interpretation reference completeness.

Final consolidated validation script:

sql/phase_h2_final_validation.sql

### 8.1 Main reconciliation controls

| Year | Collisions | Casualties | KSI casualties |
|---|---:|---:|---:|
| 2023 | 104258 | 132977 | 27654 |
| 2024 | 100927 | 128272 | 27642 |
| 2025 | 101525 | 127883 | 29296 |
| Total | 306710 | 389132 | 84592 |

Overall casualty severity:

| Severity | Count |
|---|---:|
| Fatal | 4764 |
| Serious | 79828 |
| Slight | 304540 |
| Total | 389132 |

Overall recorded KSI share: 21.74%.

### 8.2 Final consolidated results

| Validation | Result |
|---|---|
| Reporting inventory and schema | PASS |
| Executive annual metrics | PASS |
| Speed-limit reconciliation across seven categories | PASS |
| District numerical reconciliation | PASS |
| District ranking reconciliation | PASS |
| Investigation eligibility | PASS |
| Investigation annual reconciliation | PASS |
| Interpretation completeness | PASS |

The above results reflect confirmed execution during H2.

These checks establish reporting consistency with the
validated project dataset and analytical definitions.

They do not independently establish the accuracy of every
original recorded collision attribute or narrative hypothesis.

## 9. Reporting security

Implementation:
sql/phase_h2_reporting_access.sql

A dedicated local reporting account was created:

road_pbi_reader@127.0.0.1

The account receives SELECT permissions on the five
curated reporting views only.

The views use SQL SECURITY DEFINER.

No database-wide SELECT or write permissions were granted
through the reporting access script.

The reporting account is separate from the authorised
setup account and existing analytical account.

The account password was generated by MySQL.

No password is embedded in the version-controlled SQL.

Connection verification confirmed the expected authenticated
account, no active roles and five SELECT grants.

Simplified positive access tests were confirmed successful.

Direct access to the underlying collision table was
confirmed denied.

Additional direct-access denial tests for every staging
and reference table were not separately documented.

The reporting account is intended for local Power BI
Desktop import.

## 10. Reproducibility and execution order

Prerequisites:

- MySQL database and analytical tables completed in Phase D.
- Validated processed collision and casualty data.
- Official STATS19 data guide.
- Python project environment and required dependencies.
- Authorised MySQL setup account.

Execute the following SQL files in dependency order:

1. phase_h2_category_mappings.sql
2. phase_h2_district_lookup.sql
3. phase_h2_collision_view.sql
4. phase_h2_casualty_view.sql
5. phase_h2_district_recurrence_view.sql
6. phase_h2_investigation_reference.sql
7. phase_h2_investigation_shortlist_view.sql
8. phase_h2_investigation_annual_view.sql
9. phase_h2_reporting_access.sql
10. phase_h2_final_validation.sql

All SQL files are located in sql/.

The district and investigation reference SQL files
are generated by their corresponding Python scripts.

Use the version-controlled generated SQL for reproducing
the current reporting layer.

The district generator protects against overwriting an
existing output file. Regeneration requires deliberate
management of the existing generated artifact.

The investigation generator allows an identical existing
output but rejects unintended differences.

The creation scripts are intended for first-time
installation against the required baseline database.

Do not blindly rerun creation scripts against an already
implemented reporting layer.

Account creation generates a new password which must
be stored securely outside the repository.

Both Python generator scripts passed Python syntax compilation.

A complete clean-database rebuild was not performed during
this phase.

## 11. Issues encountered and resolutions

### CSV header formatting

A blank line before the interpretation CSV header caused
the reference generator to reject the column structure.

The blank line was removed.

The generator subsequently passed its validation checks.

The validation requirements were not weakened.

### MySQL Workbench saved-script opening

An issue occurred when opening a saved SQL file directly
in MySQL Workbench.

The SQL contents were successfully executed using
PowerShell Get-Content and Set-Clipboard.

The root cause of the original opening issue was not
established.

Direct saved-script opening was not separately reconfirmed
at the final checkpoint.

The clipboard execution method remains a working alternative.

### Combined reporting-access query timeout

A combined row-count query against all five reporting views
encountered MySQL Error 2013 after approximately 30 seconds.

The behaviour was consistent with a client read timeout,
although the exact cause was not independently established.

Simplified individual reporting-access tests succeeded.

No server configuration or indexing changes were made
as part of resolving this checkpoint.

Full Power BI import and refresh performance remain
to be evaluated during H3.

## 12. Analytical limitations

The reporting layer inherits the limitations of the
underlying STATS19 dataset and existing project methodology.

- Recorded collisions do not represent every actual collision.
- KSI uses recorded casualty severity.
- Reporting and severity-classification changes may affect
  comparisons between study years.
- No traffic exposure or journey-distance denominators
  are available in the current project.
- KSI share is not an exposure-adjusted injury rate.
- Posted speed limit is not actual travelling speed.
- District counts are not harmonised to a consistent
  historical administrative geography.
- Approximate coordinate bounds are not official boundaries.
- Three annual observations do not establish long-term trends.
- Descriptive associations do not establish causation.
- Investigation priorities are not rankings of individual
  road-user risk.

The source release status and applicable severity guidance
must be reviewed before final portfolio publication.

No unsupported assertion about final or provisional
release status is made in this report.

## 13. Power BI readiness

The reporting layer provides the five required data sources.

| MySQL view | Planned Power BI table |
|---|---|
| vw_pbi_collisions | FactCollisions |
| vw_pbi_casualties | FactCasualties |
| vw_pbi_district_recurrence | DistrictRecurrence |
| vw_pbi_investigation_shortlist | InvestigationShortlist |
| vw_pbi_investigation_annual | InvestigationAnnual |

The date dimension will be created in Power BI.

Planned relationships:

- DimDate to FactCollisions: one-to-many.
- FactCollisions to FactCasualties: one-to-many.
- InvestigationShortlist to InvestigationAnnual: one-to-many.

Relationships will use single-direction filtering.

DistrictRecurrence remains disconnected.

Fixed investigation and geographic evidence must not be
incorrectly linked to the main report filters.

Power BI import, model relationships, DAX measures,
visualisations and refresh behaviour have not yet been
implemented or validated during H2.

## 14. Completion assessment

The Phase H2 implementation and confirmed numerical
validation requirements have been satisfied.

Deliverables include:

- Three validated reference tables.
- Two reference-generation Python scripts.
- Five curated reporting views.
- A dedicated reporting account.
- Version-controlled interpretation reference data.
- A reusable read-only SQL validation script.
- Reporting implementation and validation documentation.

The outstanding tooling and performance limitations
are documented.

Final completion requires verification and successful
commit of the H2 artifacts.

Next phase:

H3 — Power BI data import and source verification.
