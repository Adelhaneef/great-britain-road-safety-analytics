# Phase B — Source Data Understanding, Validation and Documentation

## 1. Purpose of This Document

This document records the work performed during Phase B of the Road Analysis Project. It explains the purpose of each validation step, the scripts used, the reports generated, the findings obtained so far, and the remaining work.

It is intended to serve as a permanent reference for future development, analysis, reporting, and AI-assisted work.

**Important:** Phase B is an investigation and validation stage. The checks completed so far do not prove that every aspect of the data is correct. Unresolved issues must be investigated and documented before the data is transformed or used for conclusions.

---

## 2. Project Context

The Road Analysis Project uses road-safety collision and casualty records covering 2023, 2024, and 2025.

The project is being developed in Python on Windows, using PowerShell and VS Code. The current workflow is script-based, with CSV files as the source data and separate output files for validation reports.

The broader project aims to develop a reproducible data analytics project from real-world road-safety data. Later stages may include data cleaning, exploratory data analysis, statistical analysis, visualizations, dashboards, and documented insights.

The precise final analytical questions and later enhancements should be maintained in the project's main project overview document.

### Project root

`C:\Users\adelh\Documents\RoadAnalysisProject`

---

## 3. Source Data and Reference Documents

### 3.1 Raw collision and casualty data

The following six CSV files are the source datasets.

| File | Description |
|---|---|
| `data/raw/collisions_2023.csv` | Collision records for 2023 |
| `data/raw/casualties_2023.csv` | Casualty records for 2023 |
| `data/raw/collisions_2024.csv` | Collision records for 2024 |
| `data/raw/casualties_2024.csv` | Casualty records for 2024 |
| `data/raw/collisions_2025.csv` | Collision records for 2025 |
| `data/raw/casualties_2025.csv` | Casualty records for 2025 |

**Collision records and casualty records represent different entities.**

A collision is a road incident. A casualty is a person recorded as being injured or killed in connection with an incident. A single collision can have multiple casualties, and some collisions may have no casualty rows in the supplied casualty dataset.

Therefore, collision-level and casualty-level analyses must use the appropriate dataset and unit of analysis.

### 3.2 Source documentation

The following reference documents are stored in `docs/source_documents/`.

- `road_safety_data_guide.xlsx`
- `severity_adjustment_guidance.docx`
- `understanding_historical_road_safety_data.docx`

The Excel workbook contains these sheets:

- `2024_code_list`
- `2011_to_2024_conversion`

These documents should be consulted when interpreting codes, understanding field definitions, investigating changes between years, and interpreting severity-adjustment fields.

Do not assume that a field's name alone provides enough information to interpret it correctly.

---

## 4. Phase B Objectives

Phase B is intended to establish a reliable understanding of the source data before analytical transformations begin.

The objectives are:

1. Confirm which source files are present and preserve a record of their identities.
2. Inspect the columns and structure of every dataset.
3. Compare the schemas across the three years.
4. Verify the identifiers and relationships between collision and casualty records.
5. Profile observed values in important fields.
6. Compare observed codes against documented or provisionally accepted code lists.
7. Identify missing, unknown, special, and potentially unexpected values.
8. Investigate fields that may have changed definitions across years.
9. Document all findings, limitations, and decisions.
10. Preserve the original source data and avoid premature cleaning or recoding.

---

## 5. Source Manifest and File Integrity

### Script

`scripts/build_source_manifest.py`

### Command executed

```powershell
python .\scripts\build_source_manifest.py
```

### Output

`docs/source_manifest_verified.csv`

### What this step does

The source manifest records information about the source files, including their file sizes and SHA-256 hashes.

A SHA-256 hash is a fingerprint calculated from a file's contents. If the file's contents change, its hash will ordinarily change as well.

The manifest provides a way to identify the exact source files used and detect subsequent changes.

### Result

The script completed successfully and verified nine files.

The recorded manifest includes the source data and supporting documentation covered by the script.

### Interpretation and limitations

- The manifest helps establish which files were used.
- Hashes can help detect changes to those files.
- The manifest does not establish that the data is accurate, complete, or free from errors.
- If a source file is deliberately replaced or updated, the manifest should be regenerated and the change documented.
- Raw source files should be preserved. Investigations and transformations should be performed through scripts and separate outputs.

---

## 6. Schema Inspection and Comparison

### Scripts

- `scripts/inspect_source_data.py`
- `scripts/compare_schemas.py`

### Main output files

- `outputs/phase_b/column_inventory.csv`
- `outputs/phase_b/schema_comparison.csv`

### Commands

```powershell
python .\scripts/inspect_source_data.py
python .\scripts/compare_schemas.py
Get-Content .\outputs\phase_b\schema_comparison.csv
```

### Purpose

Schema inspection identifies the columns present in each CSV file.

Schema comparison checks whether the datasets from different years have compatible structures. This matters because a multi-year analysis can become unreliable if columns are missing, renamed, or represented differently.

### Results

The schema comparison produced the following results.

| Dataset group | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Collision columns | 44 | 44 | 44 |
| Casualty columns | 24 | 24 | 24 |

The comparison reported that:

- All collision datasets contain the same columns.
- All casualty datasets contain the same columns.
- No missing or extra columns were reported within either dataset group.
- Column order is identical within the collision datasets.
- Column order is identical within the casualty datasets.

### Interpretation

The datasets have structurally consistent schemas across the three years.

This is a useful foundation for multi-year processing because the same column names are available in each corresponding dataset.

However, **identical schemas do not guarantee identical field definitions, collection methods, meanings, or data quality**.

A field may be present in every year while its meaning or availability differs between years.

### Fields requiring particular attention

The following fields need further investigation before they are combined or interpreted as equivalent:

- `junction_detail_historic`
- `junction_detail`
- `pedestrian_crossing_human_control_historic`
- `pedestrian_crossing_physical_facilities_historic`
- `pedestrian_crossing`
- Adjusted-severity fields
- `escooter_flag`

The source documentation, especially the historical conversion sheet, must be consulted before deciding how to handle these fields.

---

## 7. Collision and Casualty Key Validation

### Script

`scripts/validate_collision_keys.py`

### Main output

`outputs/phase_b/key_validation_report.csv`

### Command executed

```powershell
python .\scripts\validate_collision_keys.py
Get-Content .\outputs\phase_b\key_validation_report.csv
```

### Purpose

Collision and casualty datasets must be linked correctly before combined analysis is performed.

If a casualty is linked to the wrong collision, the resulting analysis may incorrectly attribute injuries, road conditions, or other characteristics to an incident.

This validation step checks identifiers, uniqueness, relationships, and casualty counts.

### Key fields

**`collision_index`**

This is the collision identifier used to connect collision records to casualty records. It is constructed using the collision year and collision reference number.

It is the appropriate linking field for these datasets rather than relying on `collision_ref_no` alone.

**`collision_ref_no`**

This is a within-year collision reference number. It should not be assumed to be unique across all three years.

**`casualty_reference`**

This identifies a casualty within the relevant collision context. It should be checked together with `collision_index`, rather than assumed to be globally unique across all collisions and years.

### Validation rules implemented

The script checks conditions including:

- Required identifier columns exist.
- `collision_index` is not missing in collision datasets.
- `collision_index` is unique within each collision dataset.
- `collision_year` matches the year represented by the collision file.
- Casualty records contain their required collision identifier.
- Casualty references are present.
- The combination of `collision_index` and `casualty_reference` is not duplicated within each casualty dataset.
- Each casualty's collision identifier exists in the corresponding year's collision dataset.
- The reported `number_of_casualties` for a collision agrees with the number of linked casualty rows.

### Results

The reported validation results were:

- 27 validation checks: PASS.
- Reported issue count: 0.

### Interpretation

The implemented identifier and collision-to-casualty relationship checks passed.

This supports the use of the identifiers for subsequent analysis, subject to the limitations of the rules implemented.

It does not prove that every field is correct or that every possible relationship problem has been tested. Future changes to the validation rules should be documented and rerun against the source files.

---

## 8. Field Value Profiling

### Script

`scripts/profile_field_values.py`

### Output

`outputs/phase_b/field_value_profiles.csv`

### Commands executed

```powershell
python .\scripts\profile_field_values.py
Get-Content .\outputs\phase_b\field_value_profiles.csv -TotalCount 45
```

### Purpose

Profiling provides an initial picture of the values found in important fields.

It helps identify:

- Common and uncommon categories.
- The distribution of severity values.
- Possible special codes.
- Fields that need further investigation.
- Differences in value distributions between years.

### Fields examined

The report includes profiles of selected fields such as:

- `collision_severity`
- `road_type`
- `speed_limit`
- `light_conditions`
- `weather_conditions`
- `road_surface_conditions`
- `urban_or_rural_area`

### Examples from the 2023 collision data

The initial report showed 104,258 collision records in the 2023 collision dataset.

For `collision_severity`:

| Code | Count | Percentage |
|---|---:|---:|
| 3 | 79,298 | 76.0594% |
| 2 | 23,438 | 22.4808% |
| 1 | 1,522 | 1.4598% |

According to the source guide, these codes represent:

- `1` — Fatal
- `2` — Serious
- `3` — Slight

For `speed_limit`, the most common observed values included 30, 20, 60, 40, 70, and 50.

For `road_type`, the most common observed values included 6, 3, 1, 9, 2, and 7.

### Important limitation

The profiling report labels observed values as `REVIEW`. That label is part of the profiling process and does not mean that every value is erroneous.

Profiling and validation are different:

- Profiling describes what is present.
- Validation checks values against defined rules.
- Investigation determines whether a finding is legitimate, problematic, or needs special treatment.

The reported 122,921 rows in the profiling output should not be interpreted as the number of collision records or as a count of errors. The report contains field-value profile entries, not simply one row per source record.

---

## 9. Field-Code Validation

### Script

`scripts/validate_field_codes.py`

### Output

`outputs/phase_b/field_code_validation.csv`

### Commands executed

```powershell
python .\scripts\validate_field_codes.py
Get-Content .\outputs\phase_b\field_code_validation.csv -TotalCount 60
```

### Purpose

This script compares observed values in selected fields against accepted-code lists defined in the script.

It assigns one of four statuses:

| Status | Meaning |
|---|---|
| `VALID_CODE` | The value appears in the script's accepted-code list and is not classified as special |
| `SPECIAL_CODE_CHECK_MEANING` | The value is accepted but requires interpretation as a special code |
| `UNEXPECTED_CODE` | The value does not appear in the script's accepted-code list and needs investigation |
| `MISSING_VALUE` | The selected field contains a blank or missing value |

The accepted-code lists must be checked against the official documentation. An unexpected code is a candidate for investigation, not automatically proof of an error.

### Results

The script reported:

| Status | Count |
|---|---:|
| `VALID_CODE` | 3,817,335 |
| `SPECIAL_CODE_CHECK_MEANING` | 192,873 |
| `UNEXPECTED_CODE` | 0 |
| `MISSING_VALUE` | 0 |

The counts are observations across the selected fields in the six datasets. They are not counts of distinct collisions, casualties, or unique records.

### Interpretation

No unexpected codes or blank values were reported in the selected fields.

However, the result applies only to the fields and accepted-code lists implemented in the script. It does not establish that every column in the source datasets has been validated.

A code can be syntactically accepted and still require special handling for analysis.

---

## 10. Important Special Codes and Their Meanings

The supplied road-safety data guide describes several codes that do not represent ordinary categories.

### `collision_severity` and `casualty_severity`

- `1` — Fatal
- `2` — Serious
- `3` — Slight

These are ordinary severity categories, not missing-value indicators.

### `road_type`

- `1` — Roundabout
- `2` — One way street
- `3` — Dual carriageway
- `6` — Single carriageway
- `7` — Slip road
- `9` — Unknown
- `12` — One way street/Slip road
- `-1` — Data missing or out of range

### `speed_limit`

- `20`, `30`, `40`, `50`, `60`, `70` — Recorded speed-limit categories.
- `99` — Unknown, self-reported.
- `-1` — Missing or out of range.

### `light_conditions`

- `1` — Daylight
- `4` — Darkness, lights lit
- `5` — Darkness, lights unlit
- `6` — Darkness, no lighting
- `7` — Darkness, lighting unknown
- `-1` — Missing or out of range

### `weather_conditions`

- `1` — Fine, no high winds
- `2` — Raining, no high winds
- `3` — Snowing, no high winds
- `4` — Fine with high winds
- `5` — Raining with high winds
- `6` — Snowing with high winds
- `7` — Fog or mist
- `8` — Other
- `9` — Unknown
- `-1` — Missing or out of range

### `road_surface_conditions`

- `1` — Dry
- `2` — Wet or damp
- `3` — Snow
- `4` — Frost or ice
- `5` — Flood over 3 cm deep
- `6` — Oil or diesel
- `7` — Mud
- `9` — Unknown
- `-1` — Missing or out of range

### `urban_or_rural_area`

- `1` — Urban
- `2` — Rural
- `3` — Unallocated
- `-1` — Missing or out of range

### `sex_of_casualty`

- `1` — Male
- `2` — Female
- `9` — Unknown, self-reported.
- `-1` — Missing or out of range.

### Injury-based fields

For `collision_injury_based` and `casualty_injury_based`:

- `0` — Based on severity reporting.
- `1` — Based on injury-code reporting.

These fields describe the basis of injury classification and should not be confused with the severity categories themselves.

### `casualty_distance_banding`

- `1` — Within 5 km of the casualty's home postcode.
- `2` — 5.001–10 km.
- `3` — 10.001–20 km.
- `4` — 20.001–100 km.
- `5` — Over 100 km.
- `-1` — Missing or out of range.

These meanings are taken from the supplied source guide as recorded during the initial investigation. Consult the guide again if a later decision depends on the exact definition.

---

## 11. Main Finding: Casualty Distance Banding

The field `casualty_distance_banding` is the most significant unresolved issue identified so far.

The observed values were:

| Year | Code `-1` | Band 1 | Band 2 | Band 3 | Band 4 | Band 5 | Total records |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2023 | 132,977 | 0 | 0 | 0 | 0 | 0 | 132,977 |
| 2024 | 17,275 | 62,711 | 17,359 | 13,438 | 13,653 | 3,836 | 128,272 |
| 2025 | 14,663 | 63,937 | 17,557 | 13,604 | 14,070 | 4,052 | 127,883 |

### Interpretation

All 132,977 casualty records in the 2023 file contain `-1` for this field.

In 2024 and 2025, all five distance bands are present alongside records with `-1`.

The proportion of `-1` values is approximately:

- 2023 — 100%.
- 2024 — 13.5%.
- 2025 — 11.5%.

### Why this matters

The field appears to have different availability across the years.

This could reflect a difference in data collection, source data, or reporting rules, but the current results do not establish the reason.

### Current decision

Do not use `casualty_distance_banding` for an unqualified three-year comparison until its availability and definition in each year have been verified.

Do not replace `-1` with zero or another distance category. Do not delete affected records.

The next investigation should consult the source documentation and, if needed, the original dataset publication notes to determine when and how this field became available.

---

## 12. Other Special-Code Findings

The special-code report also identified the following values.

| Field | Observed finding | Interpretation |
|---|---|---|
| `sex_of_casualty` | `-1` and `9` in all three years | Missing/out-of-range and unknown categories |
| `road_type` | `9` in all three years | Unknown road type |
| `weather_conditions` | `9` in all three years | Unknown weather |
| `road_surface_conditions` | `9` and `-1` in all three years | Unknown and missing/out-of-range |
| `light_conditions` | `-1` in 2024 and 2025 | Missing/out-of-range |
| `speed_limit` | Three `-1` observations in 2024 | Missing/out-of-range |
| `urban_or_rural_area` | Eight `-1` observations in 2023 | Missing/out-of-range |

These values are not automatically errors. Their impact depends on the analytical question.

For example, when calculating the distribution of known weather conditions, unknown weather should not silently be counted as a normal weather category. It may be useful to report unknown values separately and state the denominator used for percentages.

Likewise, excluding records with unknown values can change a result. Any exclusion must be justified and documented.

---

## 13. Fields Requiring Further Investigation

The following items are open tasks. They should not be treated as completed merely because the schemas match or the selected code validation passed.

### 13.1 Historic and newer junction fields

Fields:

- `junction_detail_historic`
- `junction_detail`

Both appear in the collision datasets.

The source documentation indicates that historic and newer junction-detail definitions relate to different specifications, with conversion to the newer specification relevant to the historical data.

**Next action:** Examine the `2011_to_2024_conversion` sheet and the relevant data-guide definitions. Establish which field should be used for each year and whether any conversion or comparison is justified.

Do not combine these fields simply because their names are similar.

### 13.2 Pedestrian-crossing fields

Fields:

- `pedestrian_crossing_human_control_historic`
- `pedestrian_crossing_physical_facilities_historic`
- `pedestrian_crossing`

These fields may represent different aspects of pedestrian crossings and different data specifications.

**Next action:** Verify each definition, its code list, and its relationship to the newer field. Document any year-specific interpretation before using these fields in a trend analysis.

### 13.3 Adjusted-severity fields

Fields include:

- `collision_adjusted_severity_serious`
- `collision_adjusted_severity_slight`
- `casualty_adjusted_severity_serious`
- `casualty_adjusted_severity_slight`

These fields were not identified in the code-list material examined during the initial investigation.

**Next action:** Read `severity_adjustment_guidance.docx` and inspect the actual values in these columns. Establish what the fields represent, how they should be interpreted, and whether they are appropriate for the intended analysis.

Do not assume that adjusted-severity values are ordinary categorical codes or that they can be treated identically to `collision_severity` and `casualty_severity`.

### 13.4 E-scooter flag

Field:

- `escooter_flag`

The guide indicates different introduction years for the vehicle version and the casualty version. The column inventory showed an `escooter_flag` field in the casualty files for all three years.

**Next action:** Inspect the values in each year's collision and casualty datasets, then verify the relevant version-specific definitions. Determine whether the apparent presence of the field in every year means it was populated consistently or simply retained in the schema.

Do not infer the meaning of its values from the field name alone.

### 13.5 Broader field-code coverage

The code-validation script checks selected fields rather than all columns.

**Next action:** Expand validation coverage only after documenting the relevant definitions and accepted values for additional fields. Prioritize fields required for the planned analysis rather than assuming every column must be treated in the same way.

---

## 14. Current Project File Inventory

### Scripts

| File | Purpose |
|---|---|
| `scripts/inspect_source_data.py` | Inspects source datasets and their columns |
| `scripts/compare_schemas.py` | Compares dataset schemas across years |
| `scripts/build_source_manifest.py` | Builds the verified source-file manifest |
| `scripts/validate_collision_keys.py` | Checks collision identifiers and collision-to-casualty relationships |
| `scripts/profile_field_values.py` | Profiles values in selected fields |
| `scripts/validate_field_codes.py` | Compares selected field values against accepted-code lists |

### Reports

| File | Purpose |
|---|---|
| `docs/source_manifest_verified.csv` | Records verified source-file information and hashes |
| `outputs/phase_b/column_inventory.csv` | Records source-column information |
| `outputs/phase_b/schema_comparison.csv` | Records schema comparisons |
| `outputs/phase_b/key_validation_report.csv` | Records collision-key validation checks |
| `outputs/phase_b/field_value_profiles.csv` | Records field-value profiles |
| `outputs/phase_b/field_code_validation.csv` | Records code-validation results |

### Documentation and planning files

- `docs/phase_b_data_notes.md` — this document.
- `docs/key_columns.csv` — existing key-column reference template.
- `docs/field_mapping.csv` — existing field-mapping reference template.
- `docs/source_documents/` — supplied source documentation.

The presence of a file in this inventory does not guarantee that every possible check has been completed. The reports should be regenerated whenever their scripts or source data change.

---

## 15. Reproducibility and Operating Procedure

The project is being run locally using Python and PowerShell.

When continuing work:

1. Open PowerShell in the project root.
2. Confirm that the expected project directory is active.
3. Activate the intended Python environment if it is not already active.
4. Run scripts from the project root using the relative paths documented in this file.
5. Inspect the generated reports after each script.
6. Record significant findings and decisions in the relevant documentation.
7. Preserve the original source data.
8. Avoid silently overwriting evidence or making undocumented changes.

Example commands:

```powershell
Get-Location
python .\scripts\compare_schemas.py
Get-Content .\outputs\phase_b\schema_comparison.csv
```

If a command fails, investigate the error before continuing. Do not assume that a report has been updated merely because a script file exists.

---

## 16. Current Status Summary

### Completed initial checks

- [x] Source manifest generated successfully for nine files.
- [x] Column inventory generated.
- [x] Schema comparison completed for the 2023, 2024, and 2025 datasets.
- [x] Collision-key and casualty-link validation completed, with all 27 reported checks passing.
- [x] Initial field-value profiling completed.
- [x] Selected field-code validation completed.
- [x] Special-code observations examined.
- [x] Year-specific distance-banding availability identified as an issue requiring investigation.

### Still to do

- [ ] Verify the accepted-code lists against the full relevant source documentation.
- [ ] Investigate the year-specific availability of `casualty_distance_banding`.
- [ ] Examine historic and newer junction-detail fields.
- [ ] Examine historic and newer pedestrian-crossing fields.
- [ ] Read and apply the severity-adjustment guidance.
- [ ] Investigate `escooter_flag` across collision and casualty files.
- [ ] Complete and maintain the field-mapping documentation.
- [ ] Complete and maintain the key-column documentation.
- [ ] Document final data-cleaning decisions before applying them.
- [ ] Rerun relevant checks after any future changes to source data or validation scripts.

---

## 17. Rules for Future Analysis

Anyone continuing this project should follow these principles:

1. **Do not modify the raw CSV files.** Store cleaning and transformed data separately.
2. **Do not automatically delete records containing special codes.** First establish what the codes mean and whether the records are relevant.
3. **Do not treat an unknown value as an ordinary category without explanation.**
4. **Do not assume that matching column names imply matching definitions across years.**
5. **Do not assume that zero unexpected codes means the entire dataset is clean.**
6. **Do not use adjusted-severity fields until their documentation has been examined.**
7. **Do not combine historic and newer fields without a documented mapping decision.**
8. **Keep a record of every transformation and its reason.**
9. **Use collision-level denominators for collision-level statistics and casualty-level denominators for casualty-level statistics.**
10. **Make analysis decisions reproducible through code and documentation.**
11. **Distinguish verified findings from hypotheses and unresolved questions.**
12. **When reporting results, explain the treatment of unknown, missing, and excluded values.**

---

## 18. Final Note

Phase B has established that the six source datasets have consistent column structures, that the implemented collision and casualty key checks passed, and that no unexpected values were found in the selected fields under the current accepted-code rules.

It has also identified an important difference in the availability of casualty distance banding across years and several fields whose definitions require further investigation.

The correct next step is to complete these investigations and document the resulting decisions before proceeding with broader cleaning and exploratory analysis.

This document should be updated as new findings are verified. Any unresolved question must remain explicitly marked as unresolved rather than being converted into an assumption.




## Historic and Newer Field Investigation

### Junction detail

The official `road_safety_data_guide.xlsx` workbook distinguishes `junction_detail_historic`, associated with the 2011 STATS19 specification or earlier, from `junction_detail`, associated with the 2024 STATS19 specification or data converted to that specification.

The conversion worksheet lists mappings between historic and newer codes. These mappings must be interpreted using the official field definitions rather than by comparing numeric codes directly.

Observed counts of `-1`:

| Year | `junction_detail` | `junction_detail_historic` |
|---|---:|---:|
| 2023 | 2,398 | 1 |
| 2024 | 7,005 | 59,602 |
| 2025 | 6,701 | 87,871 |

The historic field has substantially more `-1` values in 2024 and 2025 than in 2023. This indicates that its completeness differs across the supplied files.

**Decision:** Preserve both original fields. Do not use `junction_detail_historic` for direct three-year comparisons without further investigation. Use `junction_detail` as the initial candidate for analysis, subject to confirmation of consistent definitions and interpretation across years.

### Pedestrian crossing

The official workbook distinguishes two historic fields:

- `pedestrian_crossing_human_control_historic`
- `pedestrian_crossing_physical_facilities_historic`

The newer field is `pedestrian_crossing`, which uses a newer combined coding scheme. The conversion worksheet lists mappings from the historic fields to the newer field.

Observed counts of `-1`:

| Year | `pedestrian_crossing` | Historic human-control field | Historic physical-facilities field |
|---|---:|---:|---:|
| 2023 | 2,768 | 2,789 | 2,783 |
| 2024 | 1,034 | 59,298 | 59,305 |
| 2025 | 6,527 | 87,852 | 87,851 |

The historic fields contain substantially more `-1` values in 2024 and 2025 than in 2023. Their suitability for cross-year analysis is therefore limited unless the differences are explained and handled appropriately.

**Decision:** Preserve all original fields. Do not directly compare the historic fields with the newer field. Treat `pedestrian_crossing` as the initial candidate for exploratory analysis, while verifying its cross-year meaning and completeness. Do not replace `-1` with zero automatically.

### General handling rule

Historic and newer fields may use different definitions and coding systems even when they describe related concepts. Any conversion must follow the official mapping documentation and be checked against the actual data. Preserve the source columns and document transformations rather than silently overwriting original values.

These findings describe observed patterns and do not establish why the historic fields contain more `-1` values in later years.




## Severity-Adjustment Investigation

### Official guidance

The supplied `severity_adjustment_guidance.docx` describes record-level model probabilities for estimating serious and slight outcomes under an injury-based reporting system (IBRS). It states that fatal collisions and casualties are excluded from adjustment probabilities and that adjusted aggregate totals can be calculated by summing the appropriate adjusted-serious or adjusted-slight field.

The guidance also explains that estimates are more uncertain when a larger proportion of records were reported under a non-injury-based reporting system (NIBRS). Adjustment data is revised with new statistical publications.

### Validation results

The following checks passed across all six annual files:

- No missing or unrecognized values were found in the selected severity fields.
- No missing or invalid values were found in the selected injury-based flags.
- The four adjusted-severity fields contain no blank values.
- No adjustment values fell outside the range 0 to 1.
- Fatal records had zero serious and slight adjustment values.
- No non-fatal records had both adjustment values equal to zero.
- For every file, all non-fatal records had serious and slight adjustment values summing to approximately 1, within the validation tolerance of 0.999 to 1.001.

These checks confirm consistency with the expected probability structure, but do not independently verify the statistical model or publication vintage used to generate the values.

### Injury-based reporting flag

The counts of `injury_based` values change substantially between years, particularly in 2025. This flag should be considered when interpreting adjusted estimates, because the official guidance states that estimates are more uncertain when a larger proportion of records were originally reported under NIBRS.

### Decision

Retain the original adjusted-severity fields. Do not interpret individual probability values as ordinary injury-severity categories. Aggregate the appropriate adjusted-serious and adjusted-slight fields by summation when calculating adjusted estimates, following the official guidance.

Before presenting adjusted totals as final results, document the aggregation method and investigate whether the adjustment data across years is comparable in terms of model version and publication vintage.




## Severity-Adjustment Summary Results

### Aggregated results

| Dataset | Year | Raw serious | Adjusted serious | Raw slight | Adjusted slight |
|---|---:|---:|---:|---:|---:|
| Collisions | 2023 | 23,438 | 24,644.02 | 79,298 | 78,091.98 |
| Collisions | 2024 | 23,567 | 24,693.03 | 75,858 | 74,731.97 |
| Collisions | 2025 | 25,191 | 25,742.78 | 74,881 | 74,329.22 |
| Casualties | 2023 | 26,030 | 27,349.09 | 105,323 | 104,003.91 |
| Casualties | 2024 | 26,040 | 27,273.91 | 100,630 | 99,396.09 |
| Casualties | 2025 | 27,758 | 28,380.44 | 98,587 | 97,964.56 |

### Interpretation

Across all six files, the adjusted serious totals are higher than the raw serious counts, while the adjusted slight totals are lower than the raw slight counts. The adjusted serious and slight totals together equal the corresponding raw non-fatal total.

The adjustment fields are probabilities, so their sums produce estimated totals that can contain decimal values. They should not be treated as individual injury classifications.

### Injury-based reporting proportions

| Dataset | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Collisions: injury-based reporting flag = 1 | 53.73% | 58.75% | 86.53% |
| Casualties: injury-based reporting flag = 1 | 55.77% | 79.12% | 86.40% |

The proportions marked as injury-based reporting change substantially across years, particularly between 2024 and 2025 for casualties. Because the official guidance identifies reporting-system composition as a source of uncertainty, this must be considered when interpreting adjusted estimates and year-on-year trends.

### Decision

Retain both raw and adjusted measures. Use adjusted totals where appropriate for severity-adjusted analysis, but document the method and investigate adjustment-model publication vintage before making definitive comparisons between years. Do not interpret these results alone as proof of a change in underlying road safety.




## E-Scooter Flag Investigation

### Observed values

The casualty files contain the following `escooter_flag` values:

| Year | Total casualties | Flag = 1 | Flag = 0 |
|---|---:|---:|---:|
| 2023 | 132,977 | 1,117 | 131,860 |
| 2024 | 128,272 | 1,096 | 127,176 |
| 2025 | 127,883 | 1,162 | 126,721 |

The `escooter_flag` column was not found in the three collision files. The casualty files contain only the observed values 0 and 1.

### Documentation discrepancy

The supplied guide indicates that the casualty-level e-scooter flag was introduced in 2025. However, the 2023 and 2024 casualty files contain records where `escooter_flag = 1`.

The reason for this discrepancy has not yet been established. The earlier-year values must not automatically be treated as comparable with the 2025 values.

### Decision

Preserve the original field and values. Investigate the supplied documentation and historical-data conversion information before using the field for year-on-year analysis. Treat the flag as a casualty-level indicator, not a direct count of collisions.



## E-Scooter Flag: Documentation Review

### Definitions confirmed in the official code-list workbook

The `2024_code_list` worksheet defines two versions of `escooter_flag`:

- **Vehicle-level:** “Vehicle was an e-scooter” / “Vehicle was not an e-scooter”.
- **Casualty-level:** “Casualty was using an e-scooter” / “Casualty was not using an e-scooter”.

The three casualty CSV files contain the casualty-level field, with observed values 0 and 1. The field was not found in the collision CSV files.

### Remaining uncertainty

The workbook search did not find an e-scooter reference in the `2011_to_2024_conversion` worksheet. It therefore does not explain why the casualty-level flag appears in the 2023 and 2024 files when the earlier documentation review indicated that it was introduced in 2025.

### Decision

The field's meaning is documented, but its historical comparability remains unconfirmed. Preserve the field and its original values. Do not interpret the difference in flagged counts across years as a confirmed trend until the introduction date and historical-data treatment are clarified.

### Follow-up: E-Scooter Historical Availability

The supplied `understanding_historical_road_safety_data.docx` explains that certain newly introduced fields have not been backdated because of historical-data joining limitations (paragraph 20). However, neither this document nor `severity_adjustment_guidance.docx` specifically explains the e-scooter flag's introduction date or its presence in the 2023 and 2024 casualty files.

The discrepancy therefore remains unresolved.

**Final decision:** Preserve the field and its original values. Do not assume that the 2023–2025 values are directly comparable. Before using this field to report a year-on-year trend, seek field-specific confirmation from the relevant official data documentation or data provider.