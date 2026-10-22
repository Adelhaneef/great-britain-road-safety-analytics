# Phase B: Data Validation and Investigation Report

**Generated on:** 2026-10-22
**Project:** Road Analysis Project
**Scope:** Source data covering 2023, 2024, and 2025

---

## 1. Executive Summary

Phase B establishes a documented understanding of the supplied road-safety datasets before exploratory analysis begins.

The work covers:

- Source-file inventory and verification.
- Schema consistency across annual collision and casualty files.
- Collision and casualty relationship validation.
- Selected field-value and code checks.
- Investigation of historic and newer field definitions.
- Severity-adjustment probability checks and aggregation.
- E-scooter flag investigation.

**Important:** A successful validation check only establishes that the tested rule passed. It does not prove that every field is complete, correctly interpreted, or comparable across years.

## 2. Source Data Inventory

### Expected annual CSV files

| File | Status |
| --- | --- |
| `collisions_2023.csv` | Found; 44 columns; row count not re-read by this report |
| `casualties_2023.csv` | Found; 24 columns; row count not re-read by this report |
| `collisions_2024.csv` | Found; 44 columns; row count not re-read by this report |
| `casualties_2024.csv` | Found; 24 columns; row count not re-read by this report |
| `collisions_2025.csv` | Found; 44 columns; row count not re-read by this report |
| `casualties_2025.csv` | Found; 24 columns; row count not re-read by this report |

The original source CSVs are treated as read-only inputs. Validation and analysis reports are stored separately.

### Source manifest

Verified manifest contains 9 rows.

| file_name | source_url | download_date | file_size_bytes | file_size_mib | sha256 |
| --- | --- | --- | --- | --- | --- |
| collisions_2023.csv | https://www.gov.uk/government/statistical-data-sets/road-safety-open-data | 2026-10-22 | 19790001 | 18.873 | 0c01d4194b4e4c5e1b242a43c633bc30e22cf16e8becca698e63a37f71410cfa |
| casualties_2023.csv | https://www.gov.uk/government/statistical-data-sets/road-safety-open-data | 2026-10-22 | 11012867 | 10.503 | 83e509384d877535bcd566772d029a1408568114fe51a5ed66c89b677b94a46e |
| collisions_2024.csv | https://www.gov.uk/government/statistical-data-sets/road-safety-open-data | 2026-10-22 | 19208488 | 18.319 | 32a78f4662e309160f37b1ea2b82017e85e07b62a022d680da7140e88706a17c |
| casualties_2024.csv | https://www.gov.uk/government/statistical-data-sets/road-safety-open-data | 2026-10-22 | 10439101 | 9.956 | 838aad605a6ac638973f09248ef3a730dbd1de30ac8fc79dfd536e7d4a47b0f8 |
| collisions_2025.csv | https://www.gov.uk/government/statistical-data-sets/road-safety-open-data | 2026-10-22 | 19349153 | 18.453 | e699c19bdb82e47e449b6f3381ac87631865f6a31cef118c9955ba80ca870e2b |
| casualties_2025.csv | https://www.gov.uk/government/statistical-data-sets/road-safety-open-data | 2026-10-22 | 10318523 | 9.841 | b343039991f63f526bbcac0a5e6102e3a6e4c0b65d077e3ae37dbd53d1a7319a |
| road_safety_data_guide.xlsx | https://www.gov.uk/government/statistical-data-sets/road-safety-open-data | 2026-10-22 | 85112 | 0.081 | 51b08606ef3dad1ae5d4c8726241b022fc8e4bbdc910ef0e5cc2fb92b054fc12 |
| severity_adjustment_guidance.docx | https://www.gov.uk/government/statistical-data-sets/road-safety-open-data | 2026-10-22 | 18111 | 0.017 | 9a0db9e666e696a8c4e61dd6c1eccd0d957e0a5871cd7c4439d43b63893bced8 |
| understanding_historical_road_safety_data.docx | https://www.gov.uk/government/statistical-data-sets/road-safety-open-data | 2026-10-22 | 20575 | 0.02 | 99810e80f8ae2bc0fb81a94c954efcc36ed4e94e15fd968f1c9eb0e46026706b |

## 3. Schema Consistency

The previously inspected schema comparison found 44 columns in each collision file and 24 columns in each casualty file. Column names and ordering were consistent within each dataset type across 2023, 2024, and 2025.

This is evidence of structural consistency, not proof that field definitions, collection methods, or values are identical across years.

### Schema comparison report

| file_group | file_name | column_name | present | column_position | in_every_year |
| --- | --- | --- | --- | --- | --- |
| collisions | collisions_2023.csv | carriageway_hazards | True | 36 | True |
| collisions | collisions_2023.csv | carriageway_hazards_historic | True | 35 | True |
| collisions | collisions_2023.csv | collision_adjusted_severity_serious | True | 43 | True |
| collisions | collisions_2023.csv | collision_adjusted_severity_slight | True | 44 | True |
| collisions | collisions_2023.csv | collision_index | True | 1 | True |
| collisions | collisions_2023.csv | collision_injury_based | True | 42 | True |
| collisions | collisions_2023.csv | collision_ref_no | True | 3 | True |
| collisions | collisions_2023.csv | collision_severity | True | 9 | True |
| collisions | collisions_2023.csv | collision_year | True | 2 | True |
| collisions | collisions_2023.csv | date | True | 12 | True |
| collisions | collisions_2023.csv | day_of_week | True | 13 | True |
| collisions | collisions_2023.csv | did_police_officer_attend_scene_of_accident | True | 38 | True |
| collisions | collisions_2023.csv | enhanced_severity_collision | True | 41 | True |
| collisions | collisions_2023.csv | first_road_class | True | 19 | True |
| collisions | collisions_2023.csv | first_road_number | True | 20 | True |
| collisions | collisions_2023.csv | junction_control | True | 25 | True |
| collisions | collisions_2023.csv | junction_detail | True | 24 | True |
| collisions | collisions_2023.csv | junction_detail_historic | True | 23 | True |
| collisions | collisions_2023.csv | latitude | True | 7 | True |
| collisions | collisions_2023.csv | light_conditions | True | 31 | True |
| collisions | collisions_2023.csv | local_authority_district | True | 15 | True |
| collisions | collisions_2023.csv | local_authority_highway | True | 17 | True |
| collisions | collisions_2023.csv | local_authority_highway_current | True | 18 | True |
| collisions | collisions_2023.csv | local_authority_ons_district | True | 16 | True |
| collisions | collisions_2023.csv | location_easting_osgr | True | 4 | True |
| collisions | collisions_2023.csv | location_northing_osgr | True | 5 | True |
| collisions | collisions_2023.csv | longitude | True | 6 | True |
| collisions | collisions_2023.csv | lsoa_of_accident_location | True | 40 | True |
| collisions | collisions_2023.csv | number_of_casualties | True | 11 | True |
| collisions | collisions_2023.csv | number_of_vehicles | True | 10 | True |
| collisions | collisions_2023.csv | pedestrian_crossing | True | 30 | True |
| collisions | collisions_2023.csv | pedestrian_crossing_human_control_historic | True | 28 | True |
| collisions | collisions_2023.csv | pedestrian_crossing_physical_facilities_historic | True | 29 | True |
| collisions | collisions_2023.csv | police_force | True | 8 | True |
| collisions | collisions_2023.csv | road_surface_conditions | True | 33 | True |
| collisions | collisions_2023.csv | road_type | True | 21 | True |
| collisions | collisions_2023.csv | second_road_class | True | 26 | True |
| collisions | collisions_2023.csv | second_road_number | True | 27 | True |
| collisions | collisions_2023.csv | special_conditions_at_site | True | 34 | True |
| collisions | collisions_2023.csv | speed_limit | True | 22 | True |

_Showing 40 of 204 rows. See the original CSV report for the complete results._

## 4. Collision and Casualty Key Validation

The recorded key-validation run reported 27 checks, all PASS, with zero reported issues.

Checks included:

- Required key columns exist.
- Collision identifiers are present and unique per annual file.
- Collision year agrees with the file year.
- Casualty references are present.
- The combination of collision identifier and casualty reference is unique within each annual casualty file.
- Each casualty links to a collision in the corresponding year.
- Reported casualty totals agree with the number of linked casualty records.

These checks support using `collision_index` to link collision and casualty records. They do not validate every possible relationship or every field in the datasets.

### Key-validation report

| check | file_name | status | issue_count | details |
| --- | --- | --- | --- | --- |
| Required columns exist | collisions_2023.csv | PASS | 0 | collision_index and collision_year are present. |
| Missing collision_index | collisions_2023.csv | PASS | 0 | Checks for blank or missing collision IDs. |
| Duplicate collision_index | collisions_2023.csv | PASS | 0 | Counts extra rows with a repeated, nonblank collision ID. |
| Collision year matches file | collisions_2023.csv | PASS | 0 | Expected collision_year to be 2023. |
| Required columns exist | collisions_2024.csv | PASS | 0 | collision_index and collision_year are present. |
| Missing collision_index | collisions_2024.csv | PASS | 0 | Checks for blank or missing collision IDs. |
| Duplicate collision_index | collisions_2024.csv | PASS | 0 | Counts extra rows with a repeated, nonblank collision ID. |
| Collision year matches file | collisions_2024.csv | PASS | 0 | Expected collision_year to be 2024. |
| Required columns exist | collisions_2025.csv | PASS | 0 | collision_index and collision_year are present. |
| Missing collision_index | collisions_2025.csv | PASS | 0 | Checks for blank or missing collision IDs. |
| Duplicate collision_index | collisions_2025.csv | PASS | 0 | Counts extra rows with a repeated, nonblank collision ID. |
| Collision year matches file | collisions_2025.csv | PASS | 0 | Expected collision_year to be 2025. |
| Required columns exist | casualties_2023.csv | PASS | 0 | collision_index and casualty_reference are present. |
| Missing casualty collision_index | casualties_2023.csv | PASS | 0 | Casualty rows with a blank or missing collision ID. |
| Missing casualty_reference | casualties_2023.csv | PASS | 0 | Casualty rows with a blank or missing casualty reference. |
| Duplicate casualty reference within collision | casualties_2023.csv | PASS | 0 | Counts repeated collision_index and casualty_reference pairs. |
| Casualty collision exists | casualties_2023.csv | PASS | 0 | Casualty rows whose collision_index is absent from collisions_2023.csv. Investigate before changing data. |
| Reported vs actual casualty count | casualties_2023.csv | PASS | 0 | Collisions where number_of_casualties differs from the number of matching casualty rows. Investigate differences. |
| Required columns exist | casualties_2024.csv | PASS | 0 | collision_index and casualty_reference are present. |
| Missing casualty collision_index | casualties_2024.csv | PASS | 0 | Casualty rows with a blank or missing collision ID. |
| Missing casualty_reference | casualties_2024.csv | PASS | 0 | Casualty rows with a blank or missing casualty reference. |
| Duplicate casualty reference within collision | casualties_2024.csv | PASS | 0 | Counts repeated collision_index and casualty_reference pairs. |
| Casualty collision exists | casualties_2024.csv | PASS | 0 | Casualty rows whose collision_index is absent from collisions_2024.csv. Investigate before changing data. |
| Reported vs actual casualty count | casualties_2024.csv | PASS | 0 | Collisions where number_of_casualties differs from the number of matching casualty rows. Investigate differences. |
| Required columns exist | casualties_2025.csv | PASS | 0 | collision_index and casualty_reference are present. |
| Missing casualty collision_index | casualties_2025.csv | PASS | 0 | Casualty rows with a blank or missing collision ID. |
| Missing casualty_reference | casualties_2025.csv | PASS | 0 | Casualty rows with a blank or missing casualty reference. |
| Duplicate casualty reference within collision | casualties_2025.csv | PASS | 0 | Counts repeated collision_index and casualty_reference pairs. |
| Casualty collision exists | casualties_2025.csv | PASS | 0 | Casualty rows whose collision_index is absent from collisions_2025.csv. Investigate before changing data. |
| Reported vs actual casualty count | casualties_2025.csv | PASS | 0 | Collisions where number_of_casualties differs from the number of matching casualty rows. Investigate differences. |

## 5. Field Profiling and Code Validation

Field profiling records observed values and their frequencies. Profiling labels such as `REVIEW` are not automatic error classifications.

The field-value profiling report contains 122,921 rows.

The complete value-frequency report is available at `outputs/phase_b/field_value_profiles.csv`. It is kept separate because it contains many individual values.

### Selected field-code validation

The previous run reported zero `UNEXPECTED_CODE` results. Special values were flagged for interpretation rather than automatically treated as errors.

| status | count |
| --- | --- |
| VALID_CODE | 142 |
| SPECIAL_CODE_CHECK_MEANING | 25 |

An encoded value such as `-1` can represent a documented special condition. It must not automatically be converted to zero or treated as a blank value.

## 6. Historic and Newer Field Definitions

The historic-field investigations found that some old and new codes map differently, and some conversions lose distinctions that existed in the historic specification.

### Junction fields

- `junction_detail_historic` and `junction_detail` are distinct fields and should not be assumed equivalent.
- Some historic junction types map to the same newer code, so the original distinction may not be retained.
- Historic-field `-1` counts rise substantially in the 2024 and 2025 files. Their meaning should be preserved as documented rather than replaced with zero.

### Pedestrian crossing fields

- The datasets contain historic human-control and physical-facility fields, alongside a newer `pedestrian_crossing` field.
- The historic fields show substantial changes in `-1` counts between years.
- Do not directly compare old and new representations without documented conversion and a clear analytical rationale.

### Historic mapping report

| sheet_name | excel_row | table | field name | code/format | label | note | 2011 format variable | 2011 format value | 2011 format label | 2024 format variable | 2024 format value | 2024 format label |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2024_code_list | 1279 | collision | junction_detail_historic | 0.0 | Not at junction or within 20 metres | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1280 | collision | junction_detail_historic | 1.0 | Roundabout | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1281 | collision | junction_detail_historic | 2.0 | Mini-roundabout | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1282 | collision | junction_detail_historic | 3.0 | T or staggered junction | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1283 | collision | junction_detail_historic | 5.0 | Slip road | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1284 | collision | junction_detail_historic | 6.0 | Crossroads | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1285 | collision | junction_detail_historic | 7.0 | More than 4 arms (not roundabout) | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1286 | collision | junction_detail_historic | 8.0 | Private drive or entrance | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1287 | collision | junction_detail_historic | 9.0 | Other junction | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1288 | collision | junction_detail_historic | 99.0 | unknown (self reported) | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1289 | collision | junction_detail_historic | -1.0 | Data missing or out of range | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1290 | collision | junction_detail | 0.0 | Not at junction or within 20 metres | New field added with the 2024 data - data collected in or converted to the 2024 STATS19 specification |  |  |  |  |  |  |
| 2024_code_list | 1291 | collision | junction_detail | 13.0 | T or staggered junction | New field added with the 2024 data - data collected in or converted to the 2024 STATS19 specification |  |  |  |  |  |  |
| 2024_code_list | 1292 | collision | junction_detail | 16.0 | Crossroads | New field added with the 2024 data - data collected in or converted to the 2024 STATS19 specification |  |  |  |  |  |  |
| 2024_code_list | 1293 | collision | junction_detail | 17.0 | Junction with more than four arms (not roundabout) | New field added with the 2024 data - data collected in or converted to the 2024 STATS19 specification |  |  |  |  |  |  |
| 2024_code_list | 1294 | collision | junction_detail | 18.0 | Using private drive or entrance | New field added with the 2024 data - data collected in or converted to the 2024 STATS19 specification |  |  |  |  |  |  |
| 2024_code_list | 1295 | collision | junction_detail | 19.0 | Other junction | New field added with the 2024 data - data collected in or converted to the 2024 STATS19 specification |  |  |  |  |  |  |
| 2024_code_list | 1296 | collision | junction_detail | 99.0 | unknown (self reported) | New field added with the 2024 data - data collected in or converted to the 2024 STATS19 specification |  |  |  |  |  |  |
| 2024_code_list | 1297 | collision | junction_detail | -1.0 | Data missing or out of range | New field added with the 2024 data - data collected in or converted to the 2024 STATS19 specification |  |  |  |  |  |  |
| 2024_code_list | 1298 | collision | junction_control | 0.0 | Not at junction or within 20 metres |  |  |  |  |  |  |  |
| 2024_code_list | 1299 | collision | junction_control | 1.0 | Authorised person |  |  |  |  |  |  |  |
| 2024_code_list | 1300 | collision | junction_control | 2.0 | Auto traffic signal |  |  |  |  |  |  |  |
| 2024_code_list | 1301 | collision | junction_control | 3.0 | Stop sign |  |  |  |  |  |  |  |
| 2024_code_list | 1302 | collision | junction_control | 4.0 | Give way or uncontrolled |  |  |  |  |  |  |  |
| 2024_code_list | 1303 | collision | junction_control | -1.0 | Data missing or out of range |  |  |  |  |  |  |  |
| 2024_code_list | 1304 | collision | junction_control | 9.0 | unknown (self reported) |  |  |  |  |  |  |  |
| 2024_code_list | 1305 | collision | second_road_class | 0.0 | Not at junction or within 20 metres |  |  |  |  |  |  |  |
| 2024_code_list | 1317 | collision | pedestrian_crossing_human_control_historic | 0.0 | None within 50 metres  | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1318 | collision | pedestrian_crossing_human_control_historic | 1.0 | Control by school crossing patrol | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1319 | collision | pedestrian_crossing_human_control_historic | 2.0 | Control by other authorised person | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1320 | collision | pedestrian_crossing_human_control_historic | -1.0 | Data missing or out of range | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1321 | collision | pedestrian_crossing_human_control_historic | 9.0 | unknown (self reported) | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1322 | collision | pedestrian_crossing_physical_facilities_historic | 0.0 | No physical crossing facilities within 50 metres | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1323 | collision | pedestrian_crossing_physical_facilities_historic | 1.0 | Zebra | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |
| 2024_code_list | 1324 | collision | pedestrian_crossing_physical_facilities_historic | 4.0 | Pelican, puffin, toucan or similar non-junction pedestrian light crossing | data collected in the 2011 STATS19 specification (or earlier) |  |  |  |  |  |  |

_Showing 35 of 121 rows. See the original CSV report for the complete results._

### Historic field-value report

The report contains 203 rows. Consult `outputs/phase_b/historic_field_value_review.csv` for the complete results.

## 7. Severity-Adjustment Validation

The supplied guidance describes record-level probabilities for estimating serious and slight outcomes under injury-based reporting systems. Fatal records are excluded from adjustment probabilities.

Across the six annual files, the validation script found:

- No missing selected severity or injury-based flag values.
- No missing adjusted-serious or adjusted-slight values.
- No probabilities outside the range 0 to 1.
- No fatal records with nonzero adjustment probabilities.
- No non-fatal records with both adjusted probabilities equal to zero.
- All non-fatal records had serious and slight probabilities summing to approximately 1 within the script's tolerance.

These checks support the expected numerical structure but do not establish that all years use an identical adjustment-model vintage.

### Selected validation results

| file_name | fatal_records | fatal_serious_probability_nonzero | fatal_slight_probability_nonzero | injury_based_1 | nonfatal_rows_probability_sum_near_1 | serious_probability_missing | serious_probability_outside_0_1 | serious_records | slight_probability_missing | slight_probability_outside_0_1 | slight_records | total_rows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| casualties_2023.csv | 1624.0 | 0.0 | 0.0 | 74157.0 | 131353.0 | 0.0 | 0.0 | 26030.0 | 0.0 | 0.0 | 105323.0 | 132977.0 |
| casualties_2024.csv | 1602.0 | 0.0 | 0.0 | 101483.0 | 126670.0 | 0.0 | 0.0 | 26040.0 | 0.0 | 0.0 | 100630.0 | 128272.0 |
| casualties_2025.csv | 1538.0 | 0.0 | 0.0 | 110489.0 | 126345.0 | 0.0 | 0.0 | 27758.0 | 0.0 | 0.0 | 98587.0 | 127883.0 |
| collisions_2023.csv | 1522.0 | 0.0 | 0.0 | 56017.0 | 102736.0 | 0.0 | 0.0 | 23438.0 | 0.0 | 0.0 | 79298.0 | 104258.0 |
| collisions_2024.csv | 1502.0 | 0.0 | 0.0 | 59297.0 | 99425.0 | 0.0 | 0.0 | 23567.0 | 0.0 | 0.0 | 75858.0 | 100927.0 |
| collisions_2025.csv | 1453.0 | 0.0 | 0.0 | 87848.0 | 100072.0 | 0.0 | 0.0 | 25191.0 | 0.0 | 0.0 | 74881.0 | 101525.0 |

### Raw and adjusted totals

| dataset | year | total_records | raw_serious_count | adjusted_serious_total | raw_slight_count | adjusted_slight_total | injury_based_1_percentage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collisions | 2023 | 104258 | 23438 | 24644.02427 | 79298 | 78091.97572920725 | 53.72921022847168 |
| collisions | 2024 | 100927 | 23567 | 24693.0273 | 75858 | 74731.9727 | 58.75236557115539 |
| collisions | 2025 | 101525 | 25191 | 25742.780120000003 | 74881 | 74329.21987999999 | 86.528441270623 |
| casualties | 2023 | 132977 | 26030 | 27349.09368 | 105323 | 104003.90632 | 55.76678673755612 |
| casualties | 2024 | 128272 | 26040 | 27273.91216 | 100630 | 99396.08784 | 79.11547336909068 |
| casualties | 2025 | 127883 | 27758 | 28380.44036 | 98587 | 97964.55964 | 86.39850488336995 |

The adjustment guidance warns that estimates have differing levels of uncertainty depending on reporting-system composition. The proportion marked injury-based changes materially across the years, so adjusted trends must be interpreted cautiously.

## 8. E-Scooter Flag Investigation

The official code-list workbook defines the casualty-level `escooter_flag` as indicating whether a casualty was using an e-scooter.

The casualty files contain this field in 2023, 2024, and 2025, with observed values 0 and 1. The collision files do not contain this field.

The supplied documents did not resolve why the flag has nonzero values in 2023 and 2024 despite the earlier indication that the casualty-level field was introduced in 2025.

**Decision:** Preserve the field. Its historical comparability remains unconfirmed, so do not make definitive year-on-year claims from it without field-specific confirmation.

### Observed flag counts

_No data available._

## 9. Supporting Reports and Artifacts

The following table checks for supporting reports in `outputs/phase_b`.

| Report | Status |
| --- | --- |
| `column_inventory.csv` | Available |
| `schema_comparison.csv` | Available |
| `key_validation_report.csv` | Available |
| `field_value_profiles.csv` | Available |
| `field_code_validation.csv` | Available |
| `historic_field_mapping_review.csv` | Available |
| `historic_field_value_review.csv` | Available |
| `severity_adjustment_value_summary.csv` | Available |
| `severity_adjustment_value_counts.csv` | Available |
| `severity_adjustment_validation.csv` | Available |
| `severity_adjusted_totals.csv` | Available |
| `escooter_flag_review.csv` | Available |

### Supporting scripts

The project includes scripts for source inspection, schema comparison, key validation, field profiling, field-code validation, historic mapping/value inspection, severity adjustment checks, and e-scooter investigation.
The script list should be checked against the actual `scripts` folder before committing the report.

## 10. Outstanding Caveats

1. **Field comparability:** Identical column names do not prove identical meanings or collection practices across years.
2. **Special values:** Preserve documented special codes and investigate their meaning before recoding.
3. **Historic conversions:** Some historic-to-newer mappings are lossy; retain source columns.
4. **Severity-adjustment vintage:** Confirm the relevant publication/model vintage before presenting definitive adjusted year-on-year trends.
5. **E-scooter flag:** Its presence in earlier casualty files has not been explained by the supplied documentation.
6. **Scope of validation:** The checks cover selected rules and fields, not every possible data-quality issue.

## 11. Decisions for the Next Phase

- Keep original raw CSVs unchanged.
- Use `collision_index` for collision-to-casualty relationships.
- Keep collision-level and casualty-level analyses distinct unless a specific linkage or aggregation is justified.
- Retain raw and adjusted severity measures as separate analytical variables.
- Use the official code list and conversion workbook when interpreting coded fields.
- Record assumptions and exclusions before building exploratory analysis or visualizations.

## 12. Reproducibility

This report is generated by `scripts/build_phase_b_validation_report.py`.
Re-run the validation scripts after any source-data change, then regenerate this report so it reflects the current outputs.

This document summarizes the checks performed and the limitations identified. It is not a claim that every source field has been fully validated.
