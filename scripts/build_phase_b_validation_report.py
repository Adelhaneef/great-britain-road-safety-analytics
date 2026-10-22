
from pathlib import Path
from datetime import date

import pandas as pd


# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DOCS_DIR = PROJECT_ROOT / "docs"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"

REPORT_PATH = DOCS_DIR / "phase_b_validation_report.md"

EXPECTED_RAW_FILES = [
    "collisions_2023.csv",
    "casualties_2023.csv",
    "collisions_2024.csv",
    "casualties_2024.csv",
    "collisions_2025.csv",
    "casualties_2025.csv",
]

REPORT_FILES = [
    "column_inventory.csv",
    "schema_comparison.csv",
    "key_validation_report.csv",
    "field_value_profiles.csv",
    "field_code_validation.csv",
    "historic_field_mapping_review.csv",
    "historic_field_value_review.csv",
    "severity_adjustment_value_summary.csv",
    "severity_adjustment_value_counts.csv",
    "severity_adjustment_validation.csv",
    "severity_adjusted_totals.csv",
    "escooter_flag_review.csv",
]


# ------------------------------------------------------------
# 2. HELPER FUNCTIONS
# ------------------------------------------------------------

def read_csv_if_available(path):
    """Read a CSV report if it exists."""
    if not path.exists():
        return None

    try:
        return pd.read_csv(path, low_memory=False)
    except Exception as error:
        print(f"WARNING: Could not read {path.name}: {error}")
        return None


def markdown_table(dataframe, max_rows=40):
    """Convert a DataFrame into a Markdown table without extra packages."""
    if dataframe is None or dataframe.empty:
        return "_No data available._"

    df = dataframe.head(max_rows).copy()

    def clean(value):
        if pd.isna(value):
            return ""

        text = str(value)
        text = text.replace("|", "\\|")
        text = text.replace("\r", " ").replace("\n", " ")
        return text

    headers = [clean(column) for column in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]

    for _, row in df.iterrows():
        lines.append(
            "| " + " | ".join(clean(value) for value in row) + " |"
        )

    if len(dataframe) > max_rows:
        lines.append("")
        lines.append(
            f"_Showing {max_rows} of {len(dataframe)} rows. "
            "See the original CSV report for the complete results._"
        )

    return "\n".join(lines)


def load_report(filename):
    return read_csv_if_available(OUTPUT_DIR / filename)


def add_csv_summary(lines, filename, title):
    """Add the existence, dimensions, and columns of a report."""
    path = OUTPUT_DIR / filename

    lines.append(f"### {title}")
    lines.append("")

    if not path.exists():
        lines.append(f"- **Status:** Report not found: `{filename}`")
        lines.append("")
        return

    df = read_csv_if_available(path)

    if df is None:
        lines.append("- **Status:** File exists but could not be read.")
        lines.append("")
        return

    lines.append(f"- **File:** `outputs/phase_b/{filename}`")
    lines.append(f"- **Rows:** {len(df):,}")
    lines.append(f"- **Columns:** {len(df.columns):,}")
    lines.append(
        "- **Column names:** "
        + ", ".join(f"`{column}`" for column in df.columns)
    )
    lines.append("")


# ------------------------------------------------------------
# 3. REPORT GENERATION
# ------------------------------------------------------------

def main():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    lines = []

    def add(text=""):
        lines.append(text)

    add("# Phase B: Data Validation and Investigation Report")
    add()
    add(f"**Generated on:** {date.today().isoformat()}")
    add("**Project:** Road Analysis Project")
    add("**Scope:** Source data covering 2023, 2024, and 2025")
    add()
    add("---")
    add()

    # --------------------------------------------------------
    # Executive summary
    # --------------------------------------------------------

    add("## 1. Executive Summary")
    add()
    add(
        "Phase B establishes a documented understanding of the supplied "
        "road-safety datasets before exploratory analysis begins."
    )
    add()
    add("The work covers:")
    add()
    add("- Source-file inventory and verification.")
    add("- Schema consistency across annual collision and casualty files.")
    add("- Collision and casualty relationship validation.")
    add("- Selected field-value and code checks.")
    add("- Investigation of historic and newer field definitions.")
    add("- Severity-adjustment probability checks and aggregation.")
    add("- E-scooter flag investigation.")
    add()
    add(
        "**Important:** A successful validation check only establishes "
        "that the tested rule passed. It does not prove that every field "
        "is complete, correctly interpreted, or comparable across years."
    )
    add()

    # --------------------------------------------------------
    # Source files
    # --------------------------------------------------------

    add("## 2. Source Data Inventory")
    add()
    add("### Expected annual CSV files")
    add()
    add("| File | Status |")
    add("| --- | --- |")

    for filename in EXPECTED_RAW_FILES:
        path = RAW_DIR / filename
        if path.exists():
            try:
                df = pd.read_csv(path, nrows=0)
                status = (
                    f"Found; {len(df.columns)} columns; "
                    "row count not re-read by this report"
                )
            except Exception as error:
                status = f"Found, but header read failed: {error}"
        else:
            status = "MISSING"

        add(f"| `{filename}` | {status} |")

    add()
    add(
        "The original source CSVs are treated as read-only inputs. "
        "Validation and analysis reports are stored separately."
    )
    add()

    add("### Source manifest")
    add()
    manifest_path = DOCS_DIR / "source_manifest_verified.csv"
    manifest = read_csv_if_available(manifest_path)

    if manifest is not None:
        add(f"Verified manifest contains {len(manifest):,} rows.")
        add()
        add(markdown_table(manifest, max_rows=20))
    else:
        add(
            "`docs/source_manifest_verified.csv` was not found or could "
            "not be read. Check the source-manifest generation step."
        )

    add()

    # --------------------------------------------------------
    # Schema
    # --------------------------------------------------------

    add("## 3. Schema Consistency")
    add()
    add(
        "The previously inspected schema comparison found 44 columns "
        "in each collision file and 24 columns in each casualty file. "
        "Column names and ordering were consistent within each dataset "
        "type across 2023, 2024, and 2025."
    )
    add()
    add(
        "This is evidence of structural consistency, not proof that "
        "field definitions, collection methods, or values are identical "
        "across years."
    )
    add()

    schema = load_report("schema_comparison.csv")

    if schema is not None:
        add("### Schema comparison report")
        add()
        add(markdown_table(schema, max_rows=40))
    else:
        add(
            "The schema comparison output is missing. Re-run "
            "`scripts/compare_schemas.py`."
        )

    add()

    # --------------------------------------------------------
    # Key validation
    # --------------------------------------------------------

    add("## 4. Collision and Casualty Key Validation")
    add()
    add(
        "The recorded key-validation run reported 27 checks, all PASS, "
        "with zero reported issues."
    )
    add()
    add("Checks included:")
    add()
    add("- Required key columns exist.")
    add("- Collision identifiers are present and unique per annual file.")
    add("- Collision year agrees with the file year.")
    add("- Casualty references are present.")
    add(
        "- The combination of collision identifier and casualty "
        "reference is unique within each annual casualty file."
    )
    add("- Each casualty links to a collision in the corresponding year.")
    add(
        "- Reported casualty totals agree with the number of linked "
        "casualty records."
    )
    add()
    add(
        "These checks support using `collision_index` to link collision "
        "and casualty records. They do not validate every possible "
        "relationship or every field in the datasets."
    )
    add()

    key_report = load_report("key_validation_report.csv")

    if key_report is not None:
        add("### Key-validation report")
        add()
        add(markdown_table(key_report, max_rows=40))
    else:
        add(
            "The key-validation report is missing. Re-run "
            "`scripts/validate_collision_keys.py`."
        )

    add()

    # --------------------------------------------------------
    # Field profiling and code validation
    # --------------------------------------------------------

    add("## 5. Field Profiling and Code Validation")
    add()
    add(
        "Field profiling records observed values and their frequencies. "
        "Profiling labels such as `REVIEW` are not automatic error "
        "classifications."
    )
    add()

    profiles = load_report("field_value_profiles.csv")

    if profiles is not None:
        add(
            f"The field-value profiling report contains "
            f"{len(profiles):,} rows."
        )
        add()
        add(
            "The complete value-frequency report is available at "
            "`outputs/phase_b/field_value_profiles.csv`. It is kept "
            "separate because it contains many individual values."
        )
    else:
        add("Field-value profiling output was not found.")

    add()
    add("### Selected field-code validation")
    add()
    add(
        "The previous run reported zero `UNEXPECTED_CODE` results. "
        "Special values were flagged for interpretation rather than "
        "automatically treated as errors."
    )
    add()

    codes = load_report("field_code_validation.csv")

    if codes is not None and "status" in codes.columns:
        status_summary = (
            codes["status"]
            .fillna("<blank>")
            .value_counts()
            .rename_axis("status")
            .reset_index(name="count")
        )
        add(markdown_table(status_summary))
        add()
    elif codes is not None:
        add(
            "The validation report exists, but the expected `status` "
            "column was not found. See the original CSV."
        )
        add()
    else:
        add("Field-code validation output was not found.")
        add()

    add(
        "An encoded value such as `-1` can represent a documented "
        "special condition. It must not automatically be converted "
        "to zero or treated as a blank value."
    )
    add()

    # --------------------------------------------------------
    # Historic fields
    # --------------------------------------------------------

    add("## 6. Historic and Newer Field Definitions")
    add()
    add(
        "The historic-field investigations found that some old and new "
        "codes map differently, and some conversions lose distinctions "
        "that existed in the historic specification."
    )
    add()
    add("### Junction fields")
    add()
    add(
        "- `junction_detail_historic` and `junction_detail` are distinct "
        "fields and should not be assumed equivalent."
    )
    add(
        "- Some historic junction types map to the same newer code, "
        "so the original distinction may not be retained."
    )
    add(
        "- Historic-field `-1` counts rise substantially in the 2024 "
        "and 2025 files. Their meaning should be preserved as documented "
        "rather than replaced with zero."
    )
    add()
    add("### Pedestrian crossing fields")
    add()
    add(
        "- The datasets contain historic human-control and physical-"
        "facility fields, alongside a newer `pedestrian_crossing` field."
    )
    add(
        "- The historic fields show substantial changes in `-1` counts "
        "between years."
    )
    add(
        "- Do not directly compare old and new representations without "
        "documented conversion and a clear analytical rationale."
    )
    add()

    historic_mapping = load_report("historic_field_mapping_review.csv")
    if historic_mapping is not None:
        add("### Historic mapping report")
        add()
        add(markdown_table(historic_mapping, max_rows=35))
        add()

    historic_values = load_report("historic_field_value_review.csv")
    if historic_values is not None:
        add("### Historic field-value report")
        add()
        add(
            f"The report contains {len(historic_values):,} rows. "
            "Consult `outputs/phase_b/historic_field_value_review.csv` "
            "for the complete results."
        )
        add()

    # --------------------------------------------------------
    # Severity adjustment
    # --------------------------------------------------------

    add("## 7. Severity-Adjustment Validation")
    add()
    add(
        "The supplied guidance describes record-level probabilities "
        "for estimating serious and slight outcomes under injury-based "
        "reporting systems. Fatal records are excluded from adjustment "
        "probabilities."
    )
    add()
    add(
        "Across the six annual files, the validation script found:"
    )
    add()
    add("- No missing selected severity or injury-based flag values.")
    add("- No missing adjusted-serious or adjusted-slight values.")
    add("- No probabilities outside the range 0 to 1.")
    add("- No fatal records with nonzero adjustment probabilities.")
    add(
        "- No non-fatal records with both adjusted probabilities equal "
        "to zero."
    )
    add(
        "- All non-fatal records had serious and slight probabilities "
        "summing to approximately 1 within the script's tolerance."
    )
    add()
    add(
        "These checks support the expected numerical structure but do "
        "not establish that all years use an identical adjustment-model "
        "vintage."
    )
    add()

    severity_validation = load_report(
        "severity_adjustment_validation.csv"
    )

    if severity_validation is not None:
        desired_checks = [
            "total_rows",
            "fatal_records",
            "serious_records",
            "slight_records",
            "injury_based_1",
            "serious_probability_missing",
            "slight_probability_missing",
            "serious_probability_outside_0_1",
            "slight_probability_outside_0_1",
            "fatal_serious_probability_nonzero",
            "fatal_slight_probability_nonzero",
            "nonfatal_rows_probability_sum_near_1",
        ]

        if {"file_name", "check_name", "value"}.issubset(
            severity_validation.columns
        ):
            selected = severity_validation[
                severity_validation["check_name"].isin(desired_checks)
            ]

            pivot = selected.pivot(
                index="file_name",
                columns="check_name",
                values="value",
            ).reset_index()

            add("### Selected validation results")
            add()
            add(markdown_table(pivot, max_rows=10))
        else:
            add(
                "The severity-validation report exists but has an "
                "unexpected structure. See the original CSV."
            )

        add()
    else:
        add("Severity-adjustment validation output was not found.")
        add()

    add("### Raw and adjusted totals")
    add()

    adjusted = load_report("severity_adjusted_totals.csv")

    if adjusted is not None:
        display_columns = [
            "dataset",
            "year",
            "total_records",
            "raw_serious_count",
            "adjusted_serious_total",
            "raw_slight_count",
            "adjusted_slight_total",
            "injury_based_1_percentage",
        ]
        available_columns = [
            column for column in display_columns
            if column in adjusted.columns
        ]
        add(markdown_table(adjusted[available_columns], max_rows=10))
    else:
        add("Adjusted-total summary was not found.")

    add()
    add(
        "The adjustment guidance warns that estimates have differing "
        "levels of uncertainty depending on reporting-system composition. "
        "The proportion marked injury-based changes materially across "
        "the years, so adjusted trends must be interpreted cautiously."
    )
    add()

    # --------------------------------------------------------
    # E-scooter investigation
    # --------------------------------------------------------

    add("## 8. E-Scooter Flag Investigation")
    add()
    add(
        "The official code-list workbook defines the casualty-level "
        "`escooter_flag` as indicating whether a casualty was using an "
        "e-scooter."
    )
    add()
    add(
        "The casualty files contain this field in 2023, 2024, and 2025, "
        "with observed values 0 and 1. The collision files do not contain "
        "this field."
    )
    add()
    add(
        "The supplied documents did not resolve why the flag has "
        "nonzero values in 2023 and 2024 despite the earlier indication "
        "that the casualty-level field was introduced in 2025."
    )
    add()
    add(
        "**Decision:** Preserve the field. Its historical comparability "
        "remains unconfirmed, so do not make definitive year-on-year "
        "claims from it without field-specific confirmation."
    )
    add()

    escooter = load_report("escooter_flag_review.csv")

    if escooter is not None:
        if {
            "file_name",
            "escooter_flag_value",
            "record_count",
        }.issubset(escooter.columns):
            selected = escooter[
                escooter["escooter_flag_value"].isin(["0", "1"])
            ]
            add("### Observed flag counts")
            add()
            add(
                markdown_table(
                    selected[
                        [
                            column for column in [
                                "file_name",
                                "escooter_flag_value",
                                "record_count",
                                "percentage",
                            ]
                            if column in selected.columns
                        ]
                    ],
                    max_rows=20,
                )
            )
        else:
            add(
                "The e-scooter report exists but has an unexpected "
                "structure. See the original CSV."
            )
        add()

    # --------------------------------------------------------
    # Generated artifacts
    # --------------------------------------------------------

    add("## 9. Supporting Reports and Artifacts")
    add()
    add(
        "The following table checks for supporting reports in "
        "`outputs/phase_b`."
    )
    add()
    add("| Report | Status |")
    add("| --- | --- |")

    for filename in REPORT_FILES:
        path = OUTPUT_DIR / filename
        status = "Available" if path.exists() else "Not found"
        add(f"| `{filename}` | {status} |")

    add()
    add("### Supporting scripts")
    add()
    add(
        "The project includes scripts for source inspection, schema "
        "comparison, key validation, field profiling, field-code "
        "validation, historic mapping/value inspection, severity "
        "adjustment checks, and e-scooter investigation."
    )
    add(
        "The script list should be checked against the actual `scripts` "
        "folder before committing the report."
    )
    add()

    # --------------------------------------------------------
    # Caveats and decisions
    # --------------------------------------------------------

    add("## 10. Outstanding Caveats")
    add()
    add("1. **Field comparability:** Identical column names do not prove "
        "identical meanings or collection practices across years.")
    add(
        "2. **Special values:** Preserve documented special codes and "
        "investigate their meaning before recoding."
    )
    add(
        "3. **Historic conversions:** Some historic-to-newer mappings "
        "are lossy; retain source columns."
    )
    add(
        "4. **Severity-adjustment vintage:** Confirm the relevant "
        "publication/model vintage before presenting definitive "
        "adjusted year-on-year trends."
    )
    add(
        "5. **E-scooter flag:** Its presence in earlier casualty files "
        "has not been explained by the supplied documentation."
    )
    add(
        "6. **Scope of validation:** The checks cover selected rules "
        "and fields, not every possible data-quality issue."
    )
    add()

    add("## 11. Decisions for the Next Phase")
    add()
    add("- Keep original raw CSVs unchanged.")
    add(
        "- Use `collision_index` for collision-to-casualty relationships."
    )
    add(
        "- Keep collision-level and casualty-level analyses distinct "
        "unless a specific linkage or aggregation is justified."
    )
    add(
        "- Retain raw and adjusted severity measures as separate "
        "analytical variables."
    )
    add(
        "- Use the official code list and conversion workbook when "
        "interpreting coded fields."
    )
    add(
        "- Record assumptions and exclusions before building "
        "exploratory analysis or visualizations."
    )
    add()
    add("## 12. Reproducibility")
    add()
    add(
        "This report is generated by "
        "`scripts/build_phase_b_validation_report.py`."
    )
    add(
        "Re-run the validation scripts after any source-data change, "
        "then regenerate this report so it reflects the current outputs."
    )
    add()
    add(
        "This document summarizes the checks performed and the "
        "limitations identified. It is not a claim that every source "
        "field has been fully validated."
    )

    REPORT_PATH.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )

    print("=" * 70)
    print("PHASE B VALIDATION REPORT GENERATED")
    print("=" * 70)
    print(f"Report: {REPORT_PATH}")
    print(f"Exists: {REPORT_PATH.exists()}")
    print(f"Size: {REPORT_PATH.stat().st_size:,} bytes")
    print()
    print("Open docs/phase_b_validation_report.md in VS Code.")
    print("Review the report before committing it to Git.")


if __name__ == "__main__":
    main()
