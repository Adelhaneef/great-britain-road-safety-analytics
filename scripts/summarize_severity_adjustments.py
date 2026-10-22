
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"
OUTPUT_PATH = OUTPUT_DIR / "severity_adjusted_totals.csv"

DATASETS = {
    "collisions": {
        "severity": "collision_severity",
        "injury_based": "collision_injury_based",
        "serious": "collision_adjusted_severity_serious",
        "slight": "collision_adjusted_severity_slight",
    },
    "casualties": {
        "severity": "casualty_severity",
        "injury_based": "casualty_injury_based",
        "serious": "casualty_adjusted_severity_serious",
        "slight": "casualty_adjusted_severity_slight",
    },
}


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    for dataset_type, fields in DATASETS.items():
        for year in [2023, 2024, 2025]:
            file_path = RAW_DIR / f"{dataset_type}_{year}.csv"

            if not file_path.exists():
                print(f"WARNING: File not found: {file_path}")
                continue

            df = pd.read_csv(file_path, low_memory=False)

            required = list(fields.values())
            missing = [column for column in required if column not in df.columns]

            if missing:
                print(f"WARNING: {file_path.name} missing {missing}")
                continue

            severity = pd.to_numeric(
                df[fields["severity"]], errors="coerce"
            )
            injury_based = pd.to_numeric(
                df[fields["injury_based"]], errors="coerce"
            )
            adjusted_serious = pd.to_numeric(
                df[fields["serious"]], errors="coerce"
            )
            adjusted_slight = pd.to_numeric(
                df[fields["slight"]], errors="coerce"
            )

            row = {
                "dataset": dataset_type,
                "year": year,
                "total_records": len(df),
                "raw_fatal_count": int((severity == 1).sum()),
                "raw_serious_count": int((severity == 2).sum()),
                "raw_slight_count": int((severity == 3).sum()),
                "adjusted_serious_total": adjusted_serious.sum(),
                "adjusted_slight_total": adjusted_slight.sum(),
                "injury_based_1_count": int((injury_based == 1).sum()),
                "injury_based_0_count": int((injury_based == 0).sum()),
                "injury_based_1_percentage": (
                    (injury_based == 1).sum() / len(df) * 100
                    if len(df) else 0
                ),
            }

            results.append(row)

            print(
                f"{file_path.name}: "
                f"adjusted serious={row['adjusted_serious_total']:.2f}, "
                f"adjusted slight={row['adjusted_slight_total']:.2f}"
            )

    report = pd.DataFrame(results)

    if report.empty:
        print("ERROR: No summary results were produced.")
        return

    report.to_csv(OUTPUT_PATH, index=False)

    print("\nSummary saved to:")
    print(OUTPUT_PATH)
    print("\nNote: adjusted totals are estimates, not raw record counts.")


if __name__ == "__main__":
    main()
