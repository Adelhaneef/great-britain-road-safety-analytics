# Phase D: MySQL Database Loading and Validation Report

## 1. Purpose

Phase D loads the cleaned 2023–2025 STATS19 collision and casualty datasets into MySQL.

The objective is to create a structured, validated database suitable for analytical SQL queries and subsequent Power BI reporting.

## 2. Database Design

**Database:** `road_analysis`

Four tables were created:

| Table | Purpose |
|---|---|
| `stg_collisions` | Stores cleaned collision data before type conversion |
| `stg_casualties` | Stores cleaned casualty data before type conversion |
| `collisions` | Stores collision records using analytical data types |
| `casualties` | Stores casualty records using analytical data types |

The staging tables preserve the cleaned CSV values as text, allowing transformations to be checked before loading into the final tables.

The analytical tables use primary keys to enforce uniqueness. The casualties table also uses a foreign key to reference the collisions table.

A collision can have multiple casualties, so the tables must be analysed at their respective record levels to avoid inflated counts.

## 3. Loading Process

The database loading workflow consists of:

1. Inspecting cleaned CSV files and unusual values.
2. Creating staging and analytical tables.
3. Loading cleaned CSV data into staging tables.
4. Validating values before type conversion.
5. Generating SQL statements to populate analytical tables.
6. Loading analytical records within a database transaction.
7. Validating the loaded records against staging data.

The analytical loader uses a transaction so that an unsuccessful load can be rolled back rather than leaving partially populated analytical tables.

During development, a time-conversion error was identified and corrected before the successful analytical load.

## 4. Record Counts

| Year | Collisions | Casualties |
|---|---:|---:|
| 2023 | 104,258 | 132,977 |
| 2024 | 100,927 | 128,272 |
| 2025 | 101,525 | 127,883 |
| **Total** | **306,710** | **389,132** |

The final analytical tables contain 695,842 records in total.

All yearly counts matched the validated Phase C outputs.

## 5. Validation Results

The following checks were completed successfully:

| Validation | Result |
|---|---|
| Staging and analytical row counts | Matched |
| Yearly collision and casualty counts | Matched |
| Collision severity distributions | Matched |
| Casualty severity distributions | Matched |
| Primary-key uniqueness | Passed |
| Collision–casualty foreign-key relationships | Passed |
| Orphan casualty detection | Zero |
| Collision-reported casualty counts | Matched |
| Date and time conversions | Matched |
| Coordinate conversions | Matched |
| Source lineage reconciliation | Passed |
| Full staging-to-analytical column reconciliation | Passed |

The final reconciliation checked 47 analytical collision columns and 27 analytical casualty columns against the corresponding staging records.

No mismatches were reported.

## 6. Data Quality and Special Cases

### Missing coordinates

Fourteen collision records have missing coordinates.

These records were retained rather than deleted. Geographic analyses must exclude or separately account for records without usable coordinates.

### Historical local authority district field

The `local_authority_district` field contains `-1` for all 306,710 collision records.

This field is not suitable for geographic comparisons in the current dataset.

### Heathrow geographic code

The `local_authority_ons_district` field contains 82 records with the special value `EHEATHROW`.

These records were preserved rather than silently replaced or discarded.

### E-scooter historical comparability

The historical comparability of the e-scooter flag remains unconfirmed.

The field was preserved, but year-on-year comparisons should not be treated as established trends without further documentation.

## 7. Reproducibility

The Phase D implementation is organised into:

- `sql/phase_d_schema.sql` — database table definitions.
- `sql/phase_d_load_analytical.sql` — generated analytical loading SQL.
- `scripts/database/` — database inspection, connection testing, loading, validation and reconciliation scripts.

Database credentials are managed separately from the committed source code.

## 8. Outcome

Phase D successfully created and populated the MySQL analytical database.

The final collision and casualty tables passed record-count, relationship, conversion, lineage and column-level reconciliation checks.

The database is ready for Phase E: analytical SQL queries.

This confirms that the database loading process is internally consistent with the validated cleaned datasets. It does not independently establish that every original source value is accurate or that the data can support causal conclusions.