
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"

OUTPUT_SUMMARY = OUTPUT_DIR / "severity_adjustment_validation.csv"

DATASETS = {
    "collisions": {
        "severity_field": "collision_severity",
        "injury_based_field": "collision_injury_based",
        "serious_field": "collision_adjusted_severity_serious",
        "slight_field": "collision_adjusted_severity_slight",
    },
    "casualties": {
        "severity_field": "casualty_severity",
        "injury_based_field": "casualty_injury_based",
        "serious_field": "casualty_adjusted_severity_serious",
        "slight_field": "casualty_adjusted_severity_slight",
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
            print(f"\nInspecting {file_path.name}: {len(df):,} rows")

            required = list(fields.values())
            missing = [field for field in required if field not in df.columns]

            if missing:
                print(f"  Missing required fields: {missing}")
                continue

            severity = pd.to_numeric(
                df[fields["severity_field"]], errors="coerce"
            )
            injury_based = pd.to_numeric(
                df[fields["injury_based_field"]], errors="coerce"
            )
            serious = pd.to_numeric(
                df[fields["serious_field"]], errors="coerce"
            )
            slight = pd.to_numeric(
                df[fields["slight_field"]], errors="coerce"
            )

            probability_sum = serious + slight

            checks = {
                "total_rows": len(df),
                "fatal_records": int((severity == 1).sum()),
                "serious_records": int((severity == 2).sum()),
                "slight_records": int((severity == 3).sum()),
                "other_or_missing_severity": int(
                    (~severity.isin([1, 2, 3])).sum()
                ),
                "injury_based_0": int((injury_based == 0).sum()),
                "injury_based_1": int((injury_based == 1).sum()),
                "other_or_missing_injury_based": int(
                    (~injury_based.isin([0, 1])).sum()
                ),
                "serious_probability_missing": int(serious.isna().sum()),
                "slight_probability_missing": int(slight.isna().sum()),
                "serious_probability_outside_0_1": int(
                    ((serious < 0) | (serious > 1)).sum()
                ),
                "slight_probability_outside_0_1": int(
                    ((slight < 0) | (slight > 1)).sum()
                ),
                "fatal_serious_probability_nonzero": int(
                    ((severity == 1) & (serious != 0) & serious.notna()).sum()
                ),
                "fatal_slight_probability_nonzero": int(
                    ((severity == 1) & (slight != 0) & slight.notna()).sum()
                ),
                "probability_sum_min": (
                    probability_sum.min()
                    if probability_sum.notna().any() else None
                ),
                "probability_sum_max": (
                    probability_sum.max()
                    if probability_sum.notna().any() else None
                ),
                "probability_sum_mean": (
                    probability_sum.mean()
                    if probability_sum.notna().any() else None
                ),
                "nonfatal_rows_probability_sum_near_1": int(
                    (
                        severity.isin([2, 3])
                        & probability_sum.between(0.999, 1.001)
                    ).sum()
                ),
                "nonfatal_rows_with_both_probabilities_zero": int(
                    (
                        severity.isin([2, 3])
                        & (serious == 0)
                        & (slight == 0)
                    ).sum()
                ),
            }

            for check_name, value in checks.items():
                results.append({
                    "file_name": file_path.name,
                    "check_name": check_name,
                    "value": value,
                })
                print(f"  {check_name}: {value}")

    report = pd.DataFrame(results)
    report.to_csv(OUTPUT_SUMMARY, index=False)

    print("\n" + "=" * 70)
    print("SEVERITY-ADJUSTMENT VALIDATION FINISHED")
    print("=" * 70)
    print(f"Report saved to: {OUTPUT_SUMMARY}")
    print("These are diagnostic checks, not automatic pass/fail judgments.")


if __name__ == "__main__":
    main()
