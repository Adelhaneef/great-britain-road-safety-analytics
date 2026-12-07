# Phase H4 - Power BI Semantic Data Model

## 1. Objective

Implement the semantic model specified in the H1 dashboard
blueprint using the five reporting tables imported during H3.

Preserve the existing MySQL reporting layer and analytical
definitions. Establish predictable filtering behaviour before
implementing permanent DAX measures and dashboard visuals.

## 2. Model inventory

| Table | Rows | Columns | Grain |
|---|---:|---:|---|
| DimDate | 1096 | 11 | Calendar day |
| FactCollisions | 306710 | 18 | Collision |
| FactCasualties | 389132 | 8 | Casualty |
| DistrictRecurrence | 353 | 13 | Recorded district code |
| InvestigationShortlist | 10 | 22 | Candidate |
| InvestigationAnnual | 30 | 5 | Candidate-year |
| Total | 697331 | 77 | Mixed |

The combined row count is a structural control, not a
road-safety metric.

The model contains five imported reporting tables and one
DAX calculated calendar table.

## 3. Calendar dimension

DimDate covers 2023-01-01 through 2025-12-31.

Calendar day counts:
- 2023: 365
- 2024: 366
- 2025: 365

The calendar includes the 2024 leap day.

English month and weekday labels are explicitly generated.
Weekday numbering uses Monday = 1 and Sunday = 7.

DimDate is marked as the dedicated date table using Date.
Automatic date/time remains disabled.

Implementation: dax/phase_h4/dim_date.dax
Validation: dax/phase_h4/calendar_validation.dax

## 4. Relationships

| One side | Many side | Cardinality | Direction | Active |
|---|---|---|---|---|
| DimDate[Date] | FactCollisions[date] | 1:* | Single | Yes |
| FactCollisions[collision_index] | FactCasualties[collision_index] | 1:* | Single | Yes |
| InvestigationShortlist[candidate_id] | InvestigationAnnual[candidate_id] | 1:* | Single | Yes |

Filters propagate from the one side to the many side.

DimDate filters collisions and their associated casualties.

Collision-level road, temporal and geographic attributes
filter linked casualties without duplicating these attributes.

Casualty-only selections do not reverse-filter collisions.

DistrictRecurrence remains disconnected.

InvestigationShortlist and InvestigationAnnual form an
independent evidence subsystem.

No many-to-many or bidirectional relationships are intended.

The main analytical model is a fact-to-fact hierarchy with
a calendar dimension, rather than a conventional pure star schema.

## 5. Column sorting

| Table | Display column | Sort column |
|---|---|---|
| DimDate | Month | MonthNumber |
| DimDate | MonthShort | MonthNumber |
| DimDate | Quarter | QuarterNumber |
| DimDate | YearMonth | YearMonthSort |
| DimDate | DayOfWeek | DayOfWeekNumber |
| FactCollisions | collision_hour_label | collision_hour |
| FactCollisions | speed_limit_label | speed_limit_sort |
| FactCollisions | collision_severity_label | collision_severity |
| FactCasualties | casualty_severity_label | casualty_severity |
| InvestigationShortlist | candidate_display_label | screening_rank |

These settings preserve chronological and analytical ordering.

## 6. Default summarisation

The following columns use Do not summarize.

| Table | Columns |
|---|---|
| DimDate | Year, QuarterNumber, MonthNumber, YearMonthSort, DayOfWeekNumber |
| FactCollisions | collision_year, day_of_week, collision_severity, road_type, speed_limit, light_conditions, collision_hour, speed_limit_sort |
| FactCasualties | casualty_reference, collision_year, casualty_severity, casualty_type |
| DistrictRecurrence | rank_2023, rank_2024, rank_2025, years_in_top_20 |
| InvestigationShortlist | screening_rank, road_type, speed_limit, light_conditions, recurrence_years, distinct_district_codes, ksi_share |
| InvestigationAnnual | collision_year, ksi_share |

Identifiers, category codes, ranks and ratios must not be
automatically summed.

Ordinary additive count columns remain available.
Explicit analytical measures will be implemented during H5.

## 7. Column visibility

The following technical columns are hidden in report view.

| Table | Hidden columns |
|---|---|
| DimDate | QuarterNumber, MonthNumber, YearMonthSort, DayOfWeekNumber |
| FactCollisions | collision_index, collision_year, date, day_of_week, collision_severity, road_type, speed_limit, light_conditions, local_authority_ons_district, collision_hour, speed_limit_sort |
| FactCasualties | collision_index, casualty_reference, collision_year, casualty_severity, casualty_type |
| DistrictRecurrence | district_code |
| InvestigationShortlist | road_type, light_conditions |
| InvestigationAnnual | candidate_id |

Total hidden technical columns: 24.

Hidden columns remain available for DAX, relationships and sorting.
No source columns were deleted.

Visibility choices are reversible implementation decisions
based on the planned dashboard requirements.

## 8. Percentage formatting

InvestigationShortlist[ksi_share] and
InvestigationAnnual[ksi_share] retain Decimal Number storage.

Display format: Percentage, two decimal places.

Underlying fractions are unchanged.

Aggregate KSI shares must be calculated from summed casualty
and KSI counts rather than averaging stored percentages.

## 9. Validation results

| Validation area | Result |
|---|---|
| Calendar coverage and annual day counts | User-confirmed PASS |
| Relationship filter propagation | User-confirmed 12/12 PASS |
| Key and relationship integrity | User-confirmed 11/11 PASS |
| Sorting, visibility and summarisation | User-confirmed completed |

### Relationship issue and resolution

The initial relationship validation returned four passes and
eight failures.

Filters were not propagating through the three intended
relationship paths.

The relationship configuration was reviewed and corrected.
The subsequent execution was confirmed as 12/12 PASS.

The exact original configuration error was not independently
identified.

### Key integrity

The final checks tested duplicate keys, unmatched relationship
keys, missing collision-to-calendar matches, collision-casualty
year consistency and candidate-year uniqueness.

All 11 checks were confirmed to pass.

These tests do not independently verify every individual
source value or every possible model filter combination.

Final successful execution results were user-confirmed.
The initial relationship failure output was directly reviewed.

## 10. Reproducible artifacts

- dax/phase_h4/dim_date.dax
- dax/phase_h4/calendar_validation.dax
- dax/phase_h4/relationship_validation.dax
- dax/phase_h4/model_integrity.dax

The date dimension formula is executed using Modeling > New table.
The other three files are executed in DAX Query view.

The semantic model is saved in:

outputs/phase_h/road_safety_dashboard.pbix

The existing Git exclusion policy remains unchanged.
The PBIX must be backed up separately.

No MySQL changes or additional source imports were required.

## 11. Completion and next phase

The H4 technical implementation and confirmed validation
requirements have been satisfied.

Final completion requires committing the documentation
and reusable DAX scripts.

Next phase: H5 - Reusable DAX Measures.

Permanent analytical measures, full measure reconciliation
and dashboard visuals remain outside H4.
