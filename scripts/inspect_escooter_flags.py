
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"
OUTPUT_PATH = OUTPUT_DIR / "escooter_flag_review.csv"

results = []

for dataset_type in ["collisions", "casualties"]:
    for year in [2023, 2024, 2025]:
        file_path = RAW_DIR / f"{dataset_type}_{year}.csv"

        if not file_path.exists():
            print(f"WARNING: Missing file: {file_path}")
            continue

        df = pd.read_csv(file_path, low_memory=False)

        if "escooter_flag" not in df.columns:
            print(f"{file_path.name}: escooter_flag column not found")
            continue

        values = (
            df["escooter_flag"]
            .astype("string")
            .fillna("<BLANK>")
            .value_counts(dropna=False)
        )

        print(f"\n{file_path.name} — {len(df):,} records")
        print(values.to_string())

        for value, count in values.items():
            results.append({
                "file_name": file_path.name,
                "dataset_type": dataset_type,
                "year": year,
                "total_records": len(df),
                "escooter_flag_value": str(value),
                "record_count": int(count),
                "percentage": round(count / len(df) * 100, 4),
            })

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

pd.DataFrame(results).to_csv(OUTPUT_PATH, index=False)

print("\n" + "=" * 60)
print("E-SCOOTER FLAG INVESTIGATION COMPLETE")
print(f"Report saved to: {OUTPUT_PATH}")
print("Observed values require interpretation against the official guide.")
