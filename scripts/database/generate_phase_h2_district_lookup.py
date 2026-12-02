
"""
Phase H2.3 - Generate the Power BI district reference lookup.

Sources:
1. Official DfT STATS19 data guide.
2. ONS April 2025 Local Authority District lookup.

This script:
- Extracts and validates official district definitions.
- Safely deduplicates identical definitions.
- Adds two verified supplemental district codes.
- Retains only district codes observed in the study dataset.
- Generates a reproducible MySQL implementation script.

No raw data, cleaned data or database records are modified.
"""

from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256

import pandas as pd
from openpyxl import load_workbook


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

GUIDE_PATH = (
    PROJECT_ROOT
    / "docs/source_documents/road_safety_data_guide.xlsx"
)

COLLISIONS_PATH = (
    PROJECT_ROOT
    / "data/processed/collisions_clean.csv"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "sql/phase_h2_district_lookup.sql"
)

DISTRICT_FIELD = "local_authority_ons_district"

DFT_REFERENCE = (
    "docs/source_documents/road_safety_data_guide.xlsx"
    " | 2024_code_list | local_authority_ons_district"
)

ONS_REFERENCE = (
    "https://www.data.gov.uk/dataset/"
    "0e3ce653-deb2-4e09-8a7b-742ac02f2fb4/"
    "local-authority-district-april-2025-to-lau1-to-itl3-"
    "to-itl2-to-itl1-january-2025-lookup-in-the-1"
)

ONS_VERIFICATION_DATE = "2026-12-01"

SUPPLEMENTAL_DEFINITIONS = {
    "E08000038": "Barnsley",
    "E08000039": "Sheffield"
}

EXPECTED_SUPPLEMENTAL_COUNTS = {
    "E08000038": 364,
    "E08000039": 838
}


# ============================================================
# 2. VALIDATION HELPER
# ============================================================

def require(condition, message):
    """Stop execution when a validation condition fails."""

    if not condition:
        raise ValueError(message)


# ============================================================
# 3. READ OFFICIAL DISTRICT DEFINITIONS
# ============================================================

def read_official_definitions():

    workbook = load_workbook(
        GUIDE_PATH,
        read_only=True,
        data_only=True
    )

    try:
        sheet = workbook["2024_code_list"]

        district_rows = []

        for row_number, row in enumerate(
            sheet.iter_rows(values_only=True),
            start=1
        ):
            table, field, code, label, note = row[:5]

            if (
                table == "collision"
                and field == DISTRICT_FIELD
                and code is not None
                and label is not None
            ):
                district_rows.append(
                    (
                        row_number,
                        str(code).strip(),
                        str(label).strip()
                    )
                )

    finally:
        workbook.close()

    require(
        len(district_rows) == 423,
        "Unexpected number of official district definitions."
    )

    names_by_code = defaultdict(set)

    for _, code, name in district_rows:

        require(
            bool(code) and bool(name),
            "Empty district code or name detected."
        )

        names_by_code[code].add(name)

    conflicts = {
        code: sorted(names)
        for code, names in names_by_code.items()
        if len(names) > 1
    }

    require(
        not conflicts,
        f"Conflicting district definitions: {conflicts}"
    )

    code_counts = Counter(
        code for _, code, _ in district_rows
    )

    duplicates = {
        code: count
        for code, count in code_counts.items()
        if count > 1
    }

    require(
        duplicates == {"E09000001": 2},
        f"Unexpected duplicate definitions: {duplicates}"
    )

    official_lookup = {
        code: next(iter(names))
        for code, names in names_by_code.items()
    }

    require(
        len(official_lookup) == 422,
        "Unexpected number of unique official codes."
    )

    require(
        official_lookup.get("E09000001") == "City of London",
        "City of London definition mismatch."
    )

    require(
        official_lookup.get("EHEATHROW")
        == "London Airport (Heathrow)",
        "Heathrow definition mismatch."
    )

    require(
        official_lookup.get("E08000016") == "Barnsley",
        "Previous Barnsley definition mismatch."
    )

    require(
        official_lookup.get("E08000019") == "Sheffield",
        "Previous Sheffield definition mismatch."
    )

    print("\n========== OFFICIAL DEFINITIONS ==========")

    print("Official definition rows:", len(district_rows))
    print("Unique official codes:", len(official_lookup))
    print("Identical duplicate removed:", duplicates)
    print("Conflicting definitions:", len(conflicts))

    return official_lookup


# ============================================================
# 4. READ OBSERVED DISTRICT CODES
# ============================================================

def read_observed_districts():

    collisions = pd.read_csv(
        COLLISIONS_PATH,
        usecols=[DISTRICT_FIELD],
        dtype={DISTRICT_FIELD: "string"},
        keep_default_na=False
    )

    district_codes = collisions[DISTRICT_FIELD]

    require(
        len(collisions) == 306710,
        "Unexpected cleaned collision row count."
    )

    missing = (
        district_codes.isna()
        | district_codes.str.strip().eq("")
    )

    require(
        not missing.any(),
        "Missing district codes detected."
    )

    require(
        district_codes.eq(district_codes.str.strip()).all(),
        "Unexpected whitespace in observed district codes."
    )

    observed_counts = {
        str(code): int(count)
        for code, count in district_codes.value_counts().items()
    }

    require(
        len(observed_counts) == 353,
        "Unexpected number of observed district codes."
    )

    require(
        observed_counts.get("EHEATHROW") == 82,
        "Heathrow collision count mismatch."
    )

    print("\n========== OBSERVED DISTRICTS ==========")

    print("Total collisions:", len(collisions))
    print("Observed district codes:", len(observed_counts))
    print("Missing district codes:", int(missing.sum()))

    return observed_counts


# ============================================================
# 5. BUILD AND VALIDATE REPORTING LOOKUP
# ============================================================

def build_reporting_lookup(
    official_lookup,
    observed_counts
):

    observed_codes = set(observed_counts)
    official_codes = set(official_lookup)

    unmatched_codes = observed_codes - official_codes

    require(
        unmatched_codes == set(SUPPLEMENTAL_DEFINITIONS),
        f"Unexpected unmatched district codes: {unmatched_codes}"
    )

    unmatched_counts = {
        code: observed_counts[code]
        for code in sorted(unmatched_codes)
    }

    require(
        unmatched_counts == EXPECTED_SUPPLEMENTAL_COUNTS,
        f"Supplemental collision counts mismatch: {unmatched_counts}"
    )

    require(
        not official_codes.intersection(
            SUPPLEMENTAL_DEFINITIONS
        ),
        "Supplemental definitions overlap official codes."
    )

    reporting_rows = []

    for code in sorted(observed_codes):

        if code in official_lookup:

            name = official_lookup[code]
            mapping_source = "DfT STATS19 data guide"
            source_reference = DFT_REFERENCE

        else:

            name = SUPPLEMENTAL_DEFINITIONS[code]
            mapping_source = "ONS April 2025 LAD lookup"
            source_reference = ONS_REFERENCE

        display_label = f"{name} ({code})"

        reporting_rows.append(
            (
                code,
                name,
                display_label,
                mapping_source,
                source_reference
            )
        )

    lookup_codes = [
        row[0] for row in reporting_rows
    ]

    display_labels = [
        row[2] for row in reporting_rows
    ]

    require(
        len(reporting_rows) == 353,
        "Unexpected reporting lookup size."
    )

    require(
        len(set(lookup_codes)) == len(reporting_rows),
        "Duplicate district lookup keys detected."
    )

    require(
        len(set(display_labels)) == len(reporting_rows),
        "Duplicate district display labels detected."
    )

    require(
        set(lookup_codes) == observed_codes,
        "Reporting lookup coverage is incomplete."
    )

    # Validate field lengths against planned MySQL schema.

    field_limits = (9, 200, 220, 100, 500)

    for row in reporting_rows:

        for value, limit in zip(row, field_limits):

            require(
                0 < len(value) <= limit,
                f"Invalid reference field length: {value}"
            )

    source_counts = Counter(
        row[3] for row in reporting_rows
    )

    require(
        source_counts == {
            "DfT STATS19 data guide": 351,
            "ONS April 2025 LAD lookup": 2
        },
        f"Unexpected mapping source counts: {source_counts}"
    )

    covered_collisions = sum(
        observed_counts[code]
        for code in lookup_codes
    )

    require(
        covered_collisions == 306710,
        "Not all collision records are covered."
    )

    print("\n========== FINAL LOOKUP VALIDATION ==========")

    print("Available reference definitions:",
          len(official_lookup) + len(SUPPLEMENTAL_DEFINITIONS))

    print("DfT mappings:", source_counts["DfT STATS19 data guide"])

    print("ONS supplemental mappings:",
          source_counts["ONS April 2025 LAD lookup"])

    print("Final lookup rows:", len(reporting_rows))
    print("Unique district codes:", len(set(lookup_codes)))
    print("Unique display labels:", len(set(display_labels)))
    print("Covered collisions:", covered_collisions)
    print("Unmapped collisions: 0")
    print("Expected coverage: 100.0000%")

    return reporting_rows


# ============================================================
# 6. MYSQL STRING FORMATTING
# ============================================================

def sql_string(value):

    # Reject unexpected characters that could make SQL
    # string interpretation dependent on server settings.

    require(
        "\\" not in value
        and not any(ord(char) < 32 for char in value),
        f"Unsupported character in SQL reference value: {value}"
    )

    # SQL apostrophes are escaped by doubling them.

    return "'" + value.replace("'", "''") + "'"


# ============================================================
# 7. GENERATE MYSQL IMPLEMENTATION SCRIPT
# ============================================================

def generate_sql(reporting_rows):

    guide_hash = sha256(
        GUIDE_PATH.read_bytes()
    ).hexdigest()

    lines = [
        "-- ============================================================",
        "-- Phase H2.3: Power BI district reference lookup",
        "-- Generated by generate_phase_h2_district_lookup.py",
        "-- Database: road_analysis",
        "-- Study period: 2023-2025",
        "-- ============================================================",
        "",
        f"-- DfT guide SHA-256: {guide_hash}",
        f"-- ONS source: {ONS_REFERENCE}",
        f"-- ONS verification date: {ONS_VERIFICATION_DATE}",
        "",
        "-- Mapping decisions:",
        "-- Retain 353 observed district codes.",
        "-- Remove identical duplicate E09000001 definition.",
        "-- Supplement E08000038 and E08000039 from ONS.",
        "-- Preserve previous Barnsley and Sheffield codes.",
        "-- Preserve EHEATHROW as London Airport (Heathrow).",
        "-- No historical boundary harmonisation.",
        "-- Do not modify analytical or staging tables.",
        "",
        "USE road_analysis;",
        "",
        "CREATE TABLE ref_pbi_district (",
        "    district_code VARCHAR(9) NOT NULL,",
        "    district_name VARCHAR(200) NOT NULL,",
        "    district_display_label VARCHAR(220) NOT NULL,",
        "    mapping_source VARCHAR(100) NOT NULL,",
        "    source_reference VARCHAR(500) NOT NULL,",
        "",
        "    PRIMARY KEY (district_code),",
        "    UNIQUE KEY uq_pbi_district_display",
        "        (district_display_label)",
        "",
        ") ENGINE = InnoDB",
        "  DEFAULT CHARACTER SET = utf8mb4",
        "  COLLATE = utf8mb4_0900_ai_ci;",
        "",
        "START TRANSACTION;",
        "",
        "INSERT INTO ref_pbi_district (",
        "    district_code,",
        "    district_name,",
        "    district_display_label,",
        "    mapping_source,",
        "    source_reference",
        ") VALUES"
    ]

    for index, row in enumerate(reporting_rows):

        values = ", ".join(
            sql_string(value) for value in row
        )

        suffix = (
            ";"
            if index == len(reporting_rows) - 1
            else ","
        )

        lines.append(f"({values}){suffix}")

    lines.extend([
        "",
        "COMMIT;",
        "",
        "-- End of district reference lookup.",
        ""
    ])

    sql_content = "\n".join(lines)

    # Exclusive creation prevents accidental overwriting.

    with OUTPUT_PATH.open(
        mode="x",
        encoding="utf-8",
        newline="\n"
    ) as output_file:

        output_file.write(sql_content)

    print("\n========== GENERATED FILE ==========")

    print("DfT guide SHA-256:", guide_hash)
    print("SQL output:", OUTPUT_PATH)
    print("SQL file size:", OUTPUT_PATH.stat().st_size, "bytes")


# ============================================================
# 8. MAIN EXECUTION
# ============================================================

def main():

    print("Phase H2.3 - District lookup generation")

    require(
        GUIDE_PATH.is_file(),
        f"Missing official data guide: {GUIDE_PATH}"
    )

    require(
        COLLISIONS_PATH.is_file(),
        f"Missing cleaned collisions file: {COLLISIONS_PATH}"
    )

    require(
        not OUTPUT_PATH.exists(),
        f"Output already exists. Inspect before replacing: {OUTPUT_PATH}"
    )

    official_lookup = read_official_definitions()

    observed_counts = read_observed_districts()

    reporting_rows = build_reporting_lookup(
        official_lookup,
        observed_counts
    )

    generate_sql(reporting_rows)

    print("\nDISTRICT LOOKUP GENERATION: PASS")
    print("All generation-stage validation checks passed.")
    print("No database changes have been made.")


if __name__ == "__main__":
    main()
