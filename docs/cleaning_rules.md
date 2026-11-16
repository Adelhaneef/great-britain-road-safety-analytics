# Phase C: Cleaning Rules and Preparation Methodology

## 1. Purpose

Phase C prepares the 2023–2025 STATS19 collision and casualty datasets for analysis. The process prioritises traceability, reproducibility and transparent handling of data-quality issues.

The raw source files are preserved unchanged.

## 2. Input data

The pipeline processes collision and casualty records separately.

* Collision records represent individual recorded road collisions.
* Casualty records represent individual casualties associated with collisions.

These are different data grains. Casualty records must not be deduplicated using the collision identifier alone.

## 3. Schema validation

Before combining annual files for an entity, the pipeline compares their column names and ordering.

A schema mismatch stops the process. Differences must be investigated and documented before the affected files can be combined.

## 4. Text standardisation

Leading and trailing whitespace is removed from text values.

Original field values are otherwise retained unless an additional, documented transformation is introduced.

## 5. Data types

Identifiers are retained as strings to prevent accidental numeric conversion.

Dates and numeric fields will be converted only after their formats and meanings have been verified against the source files and official guide.

## 6. Data lineage

The prepared datasets include:

* `source_year`
* `source_file`
* `source_row_number`

These fields support traceability from prepared records to their source.

## 7. Missing values and special codes

Blank values and documented missing codes are treated separately.

A code is interpreted according to the definition of its specific field. A value is not treated as missing merely because it appears unusual.

Verified code mappings will preserve the original code and use separate label fields where appropriate.

## 8. Duplicate candidates

Exact duplicate rows and repeated identifier candidates are reported for investigation.

Repeated collision identifiers in the casualty dataset are not, by themselves, evidence of duplicate casualties.

No duplicate candidates are deleted automatically.

## 9. Date quality

The collision date field uses the `DD/MM/YYYY` format, as confirmed
during source-data inspection.

Dates are parsed using this explicit format. The original date values
are retained, while parsing failures and source-year mismatches are
flagged.

Casualty files do not contain a separate date field; collision dates
can be associated with casualties through the collision identifier
when required for analysis.

### 10. Coordinate quality

Coordinate quality is assessed using three checks:

- Completeness: whether latitude and longitude are both available.

- Numeric validity: whether both coordinates fall within valid numeric latitude and longitude ranges.
- Approximate geographic plausibility: whether complete, numerically valid coordinates fall within the project's approximate geographic screening rectangle.

The screening rectangle uses:

- Latitude: 49.5 to 61.0
- Longitude: -8.5 to 2.5

These limits are broad plausibility-screening boundaries, not an authoritative Great Britain land boundary.

The original upper latitude limit of 59.5 degrees north flagged 38 records whose coordinates were geographically consistent with the Shetland Islands. The upper limit was widened to 61.0 degrees to avoid incorrectly flagging these records.

The revised screening identified no complete numeric coordinate pairs outside the approximate rectangle.

Fourteen collision records have missing latitude and longitude values. These records are retained. Missing coordinates are treated as unknown geographic status, not as confirmed coordinates outside the screening bounds.

No records or coordinates are deleted or modified as a result of geographic screening.

Unusual coordinates are flagged for investigation rather than automatically removed. Any later mapping exclusion must be separately documented.


## 11. Collision-casualty linkage

Collision and casualty records are checked using the documented
identifier relationship.

The pipeline validates that:

- Collision identifiers are not blank or duplicated.
- Casualty collision identifiers and casualty references are not blank.
- Casualty composite keys (`collision_index`, `casualty_reference`)
  are unique.
- Every casualty collision identifier matches a collision record.
- Every collision has at least one associated casualty in the
  current source datasets.

Any failure stops the preparation process and requires investigation.
No unmatched records are automatically deleted.

## 12. Severity measures

Reported severity is the primary basis for headline descriptive analysis.

Severity-adjusted values are retained separately and must not be substituted silently for reported severity. Any adjusted analysis must be clearly labelled and interpreted according to the Department for Transport's guidance.

## 13. Exclusions

The initial preparation pipeline does not exclude records.

Any future exclusion must include a documented reason, the affected record count and the impact on analysis.

## 14. Reproducibility

The same source files and script version should produce byte-identical prepared CSV files.

Raw-input and prepared-output hashes are used to support reproducibility checks.
