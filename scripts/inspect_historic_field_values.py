
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"
OUTPUT_PATH = OUTPUT_DIR / "historic_field_value_review.csv"

FIELDS_BY_FILE_TYPE = {
    "collisions": [
        "junction_detail_historic",
        "junction_detail",
        "pedestrian_crossing_human_control_historic",
        "pedestrian_crossing_physical_facilities_historic",
        "pedestrian_crossing",
        "carriageway_hazards_historic",
        "carriageway_hazards",
    ],
    "casualties": [
        "pedestrian_road_maintenance_worker",
    ],
}


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    for file_type, fields in FIELDS_BY_FILE_TYPE.items():
        for year in [2023, 2024, 2025]:
            file_path = RAW_DIR / f"{file_type}_{year}.csv"

            if not file_path.exists():
                print(f"WARNING: File not found: {file_path}")
                continue

            print(f"\nInspecting {file_path.name}")

            df = pd.read_csv(file_path, dtype=str, low_memory=False)

            for field in fields:
                if field not in df.columns:
                    print(f"  Field not present: {field}")
                    continue

                values = df[field].fillna("").str.strip()
                counts = values.value_counts(dropna=False)

                for value, count in counts.items():
                    results.append(
                        {
                            "file_name": file_path.name,
                            "year": year,
                            "field_name": field,
                            "value": value if value else "[BLANK]",
                            "count": int(count),
                            "percentage": round(
                                count / len(df) * 100, 4
                            ) if len(df) else 0,
                            "total_file_rows": len(df),
                        }
                    )

    report = pd.DataFrame(results)

    if report.empty:
        print("\nERROR: No results were produced.")
        return

    report = report.sort_values(
        ["file_name", "field_name", "value"]
    )

    report.to_csv(OUTPUT_PATH, index=False)

    print("\n" + "=" * 70)
    print("HISTORIC FIELD VALUE REVIEW COMPLETE")
    print("=" * 70)
    print(f"Rows in report: {len(report)}")
    print(f"Report saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
