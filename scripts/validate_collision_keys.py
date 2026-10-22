
from pathlib import Path

import pandas as pd


# ------------------------------------------------------------
# PROJECT PATHS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"
REPORT_PATH = OUTPUT_DIR / "key_validation_report.csv"

YEARS = [2023, 2024, 2025]


def add_result(results, check, file_name, status, issue_count, details):
    """Add one validation result to the report."""
    results.append(
        {
            "check": check,
            "file_name": file_name,
            "status": status,
            "issue_count": int(issue_count),
            "details": details,
        }
    )


def clean_key(series):
    """Standardise key values for comparison without changing source files."""
    values = series.astype("string").str.strip()
    return values.mask(values == "")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    # Keep collision records by year for checking casualty references.
    collision_data = {}

    # --------------------------------------------------------
    # 1. CHECK COLLISION FILES
    # --------------------------------------------------------

    for year in YEARS:
        file_name = f"collisions_{year}.csv"
        file_path = RAW_DIR / file_name

        if not file_path.exists():
            add_result(
                results,
                "File exists",
                file_name,
                "FAIL",
                1,
                f"File not found: {file_path}",
            )
            continue

        df = pd.read_csv(file_path, dtype=str, low_memory=False)

        required = {"collision_index", "collision_year"}
        missing_columns = required - set(df.columns)

        if missing_columns:
            add_result(
                results,
                "Required columns exist",
                file_name,
                "FAIL",
                len(missing_columns),
                f"Missing columns: {sorted(missing_columns)}",
            )
            continue

        add_result(
            results,
            "Required columns exist",
            file_name,
            "PASS",
            0,
            "collision_index and collision_year are present.",
        )

        keys = clean_key(df["collision_index"])
        missing_count = int(keys.isna().sum())
        duplicate_count = int(keys.dropna().duplicated().sum())

        add_result(
            results,
            "Missing collision_index",
            file_name,
            "PASS" if missing_count == 0 else "FAIL",
            missing_count,
            "Checks for blank or missing collision IDs.",
        )

        add_result(
            results,
            "Duplicate collision_index",
            file_name,
            "PASS" if duplicate_count == 0 else "FAIL",
            duplicate_count,
            "Counts extra rows with a repeated, nonblank collision ID.",
        )

        # Check whether the collision_year field matches this file's year.
        recorded_year = clean_key(df["collision_year"])
        year_mismatch = int(
            (recorded_year.notna() & (recorded_year != str(year))).sum()
        )

        add_result(
            results,
            "Collision year matches file",
            file_name,
            "PASS" if year_mismatch == 0 else "REVIEW",
            year_mismatch,
            f"Expected collision_year to be {year}.",
        )

        collision_data[year] = df.copy()
        collision_data[year]["_validation_key"] = keys

    # --------------------------------------------------------
    # 2. CHECK CASUALTY FILES AND COLLISION REFERENCES
    # --------------------------------------------------------

    for year in YEARS:
        file_name = f"casualties_{year}.csv"
        file_path = RAW_DIR / file_name

        if not file_path.exists():
            add_result(
                results,
                "File exists",
                file_name,
                "FAIL",
                1,
                f"File not found: {file_path}",
            )
            continue

        df = pd.read_csv(file_path, dtype=str, low_memory=False)

        required = {"collision_index", "casualty_reference"}
        missing_columns = required - set(df.columns)

        if missing_columns:
            add_result(
                results,
                "Required columns exist",
                file_name,
                "FAIL",
                len(missing_columns),
                f"Missing columns: {sorted(missing_columns)}",
            )
            continue

        add_result(
            results,
            "Required columns exist",
            file_name,
            "PASS",
            0,
            "collision_index and casualty_reference are present.",
        )

        collision_keys = clean_key(df["collision_index"])
        casualty_refs = clean_key(df["casualty_reference"])

        missing_collision_keys = int(collision_keys.isna().sum())
        missing_casualty_refs = int(casualty_refs.isna().sum())

        add_result(
            results,
            "Missing casualty collision_index",
            file_name,
            "PASS" if missing_collision_keys == 0 else "FAIL",
            missing_collision_keys,
            "Casualty rows with a blank or missing collision ID.",
        )

        add_result(
            results,
            "Missing casualty_reference",
            file_name,
            "PASS" if missing_casualty_refs == 0 else "REVIEW",
            missing_casualty_refs,
            "Casualty rows with a blank or missing casualty reference.",
        )

        # A casualty reference should be checked within its collision,
        # not treated as a globally unique ID.
        reference_pairs = pd.DataFrame(
            {
                "collision_index": collision_keys,
                "casualty_reference": casualty_refs,
            }
        ).dropna()

        duplicate_pairs = int(
            reference_pairs.duplicated(
                ["collision_index", "casualty_reference"]
            ).sum()
        )

        add_result(
            results,
            "Duplicate casualty reference within collision",
            file_name,
            "PASS" if duplicate_pairs == 0 else "REVIEW",
            duplicate_pairs,
            "Counts repeated collision_index and casualty_reference pairs.",
        )

        # Check whether each casualty references a collision in the
        # matching year's collision file.
        if year not in collision_data:
            add_result(
                results,
                "Casualty collision exists",
                file_name,
                "REVIEW",
                0,
                "Could not check because the collision file was unavailable.",
            )
            continue

        known_keys = set(
            collision_data[year]["_validation_key"].dropna().tolist()
        )

        orphan_mask = (
            collision_keys.notna() & ~collision_keys.isin(known_keys)
        )
        orphan_count = int(orphan_mask.sum())

        add_result(
            results,
            "Casualty collision exists",
            file_name,
            "PASS" if orphan_count == 0 else "REVIEW",
            orphan_count,
            "Casualty rows whose collision_index is absent from "
            f"collisions_{year}.csv. Investigate before changing data.",
        )

        # Compare reported casualty totals against actual casualty rows.
        collision_df = collision_data[year]

        if "number_of_casualties" in collision_df.columns:
            actual_counts = collision_keys.value_counts()

            expected_counts = collision_df[
                ["_validation_key", "number_of_casualties"]
            ].copy()

            expected_counts["number_of_casualties"] = pd.to_numeric(
                expected_counts["number_of_casualties"],
                errors="coerce",
            )

            expected_counts = expected_counts.dropna(
                subset=["_validation_key", "number_of_casualties"]
            )

            expected_counts = expected_counts.drop_duplicates(
                subset=["_validation_key"]
            )

            expected_counts["_actual_casualty_rows"] = (
                expected_counts["_validation_key"].map(actual_counts).fillna(0)
            )

            mismatch_count = int(
                (
                    expected_counts["number_of_casualties"]
                    != expected_counts["_actual_casualty_rows"]
                ).sum()
            )

            add_result(
                results,
                "Reported vs actual casualty count",
                file_name,
                "REVIEW" if mismatch_count else "PASS",
                mismatch_count,
                "Collisions where number_of_casualties differs from the "
                "number of matching casualty rows. Investigate differences.",
            )

    # --------------------------------------------------------
    # 3. SAVE REPORT
    # --------------------------------------------------------

    report = pd.DataFrame(results)
    report.to_csv(REPORT_PATH, index=False)

    print("=" * 65)
    print("COLLISION KEY VALIDATION")
    print("=" * 65)

    if report.empty:
        print("No checks were completed. Review the source files.")
    else:
        print(report.to_string(index=False))

    print()
    print(f"Report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()
