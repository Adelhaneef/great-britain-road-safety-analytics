
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"

YEARS = [2023, 2024, 2025]

# Accepted codes based on the definitions checked in the
# supplied road_safety_data_guide.xlsx.
CODE_RULES = {
    "collision_severity": {"1", "2", "3"},
    "road_type": {"1", "2", "3", "6", "7", "9", "12", "-1"},
    "speed_limit": {"20", "30", "40", "50", "60", "70", "99", "-1"},
    "light_conditions": {"1", "4", "5", "6", "7", "-1"},
    "weather_conditions": {
        "1", "2", "3", "4", "5", "6", "7", "8", "9", "-1"
    },
    "road_surface_conditions": {
        "1", "2", "3", "4", "5", "6", "7", "9", "-1"
    },
    "urban_or_rural_area": {"1", "2", "3", "-1"},
    "collision_injury_based": {"0", "1"},
    "casualty_severity": {"1", "2", "3"},
    "sex_of_casualty": {"1", "2", "9", "-1"},
    "casualty_injury_based": {"0", "1"},
    "casualty_distance_banding": {"1", "2", "3", "4", "5", "-1"},
}

# Values that have a special meaning, such as unknown or missing.
SPECIAL_CODES = {
    "road_type": {"9", "-1"},
    "speed_limit": {"99", "-1"},
    "light_conditions": {"-1"},
    "weather_conditions": {"9", "-1"},
    "road_surface_conditions": {"9", "-1"},
    "urban_or_rural_area": {"-1"},
    "sex_of_casualty": {"9", "-1"},
    "casualty_distance_banding": {"-1"},
}


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    for year in YEARS:
        for group, fields in [
            ("collisions", [
                "collision_severity",
                "road_type",
                "speed_limit",
                "light_conditions",
                "weather_conditions",
                "road_surface_conditions",
                "urban_or_rural_area",
                "collision_injury_based",
            ]),
            ("casualties", [
                "casualty_severity",
                "sex_of_casualty",
                "casualty_injury_based",
                "casualty_distance_banding",
            ]),
        ]:
            file_name = f"{group}_{year}.csv"
            file_path = RAW_DIR / file_name

            if not file_path.exists():
                print(f"WARNING: Missing file: {file_path}")
                continue

            df = pd.read_csv(file_path, dtype=str, low_memory=False)

            for field in fields:
                if field not in df.columns:
                    results.append({
                        "file_name": file_name,
                        "field_name": field,
                        "value": "",
                        "count": 0,
                        "status": "FIELD_NOT_FOUND",
                    })
                    continue

                values = df[field].astype("string").str.strip()
                values = values.mask(values == "")
                counts = values.value_counts(dropna=False)

                for value, count in counts.items():
                    if pd.isna(value):
                        display_value = "<MISSING>"
                        status = "MISSING_VALUE"
                    else:
                        display_value = str(value)

                        if display_value not in CODE_RULES[field]:
                            status = "UNEXPECTED_CODE"
                        elif display_value in SPECIAL_CODES.get(field, set()):
                            status = "SPECIAL_CODE_CHECK_MEANING"
                        else:
                            status = "VALID_CODE"

                    results.append({
                        "file_name": file_name,
                        "field_name": field,
                        "value": display_value,
                        "count": int(count),
                        "status": status,
                    })

    report = pd.DataFrame(results)
    report_path = OUTPUT_DIR / "field_code_validation.csv"
    report.to_csv(report_path, index=False)

    print("=" * 65)
    print("FIELD CODE VALIDATION")
    print("=" * 65)

    if report.empty:
        print("No results were produced.")
    else:
        print("Status summary:")
        print(report.groupby("status")["count"].sum().to_string())

        unexpected = report[report["status"] == "UNEXPECTED_CODE"]
        missing = report[report["status"] == "MISSING_VALUE"]

        print(f"\nUnexpected code entries: {len(unexpected)}")
        print(f"Fields with missing values: {len(missing)}")
        print(f"\nReport saved to: {report_path}")

        if not unexpected.empty:
            print("\nUnexpected codes to investigate:")
            print(unexpected.to_string(index=False))


if __name__ == "__main__":
    main()
