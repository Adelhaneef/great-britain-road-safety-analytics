
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"

YEARS = [2023, 2024, 2025]

# These are categorical fields worth examining before analysis.
COLLISION_FIELDS = [
    "collision_severity",
    "road_type",
    "speed_limit",
    "light_conditions",
    "weather_conditions",
    "road_surface_conditions",
    "urban_or_rural_area",
    "junction_detail_historic",
    "junction_detail",
    "collision_injury_based",
    "collision_adjusted_severity_serious",
    "collision_adjusted_severity_slight",
]

CASUALTY_FIELDS = [
    "casualty_class",
    "sex_of_casualty",
    "age_band_of_casualty",
    "casualty_severity",
    "casualty_type",
    "casualty_injury_based",
    "casualty_adjusted_severity_serious",
    "casualty_adjusted_severity_slight",
    "casualty_distance_banding",
    "escooter_flag",
]


def profile_file(file_path, file_name, fields, results):
    if not file_path.exists():
        print(f"WARNING: File not found: {file_path}")
        return

    df = pd.read_csv(file_path, dtype=str, low_memory=False)

    for field in fields:
        if field not in df.columns:
            results.append(
                {
                    "file_name": file_name,
                    "field_name": field,
                    "value": "",
                    "count": 0,
                    "percentage": "",
                    "status": "FIELD_NOT_FOUND",
                }
            )
            continue

        values = df[field].astype("string").str.strip()
        values = values.mask(values == "")
        counts = values.value_counts(dropna=False)
        total_rows = len(df)

        for value, count in counts.items():
            is_missing = pd.isna(value)

            results.append(
                {
                    "file_name": file_name,
                    "field_name": field,
                    "value": "<MISSING>" if is_missing else str(value),
                    "count": int(count),
                    "percentage": (
                        round(count / total_rows * 100, 4)
                        if total_rows else 0
                    ),
                    "status": (
                        "MISSING_VALUE" if is_missing else "REVIEW"
                    ),
                }
            )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    for year in YEARS:
        collision_name = f"collisions_{year}.csv"
        casualty_name = f"casualties_{year}.csv"

        profile_file(
            RAW_DIR / collision_name,
            collision_name,
            COLLISION_FIELDS,
            results,
        )

        profile_file(
            RAW_DIR / casualty_name,
            casualty_name,
            CASUALTY_FIELDS,
            results,
        )

    report = pd.DataFrame(results)

    report_path = OUTPUT_DIR / "field_value_profiles.csv"
    report.to_csv(report_path, index=False)

    print("=" * 65)
    print("FIELD VALUE PROFILING")
    print("=" * 65)
    print(f"Rows profiled: {len(report)}")
    print(f"Report saved to: {report_path}")
    print()
    print("This report lists observed values and their frequencies.")
    print("REVIEW means the value still needs to be checked against")
    print("the official data guide. It does not mean the value is invalid.")


if __name__ == "__main__":
    main()
