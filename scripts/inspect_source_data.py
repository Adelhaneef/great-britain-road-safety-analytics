import csv
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"

FILES = [
    "collisions_2023.csv",
    "casualties_2023.csv",
    "collisions_2024.csv",
    "casualties_2024.csv",
    "collisions_2025.csv",
    "casualties_2025.csv",
]

SAMPLE_ROWS = 5


def inspect_file(filename: str) -> dict:
    path = RAW_DIR / filename

    if not path.is_file():
        raise FileNotFoundError(f"Missing source file: {path}")

    print("\n" + "=" * 80)
    print(f"FILE: {filename}")
    print(f"SIZE: {path.stat().st_size:,} bytes")

    # Read only the header using the CSV module.
    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.reader(file)
        columns = next(reader, None)

    if not columns:
        raise ValueError(f"Empty file or missing header: {filename}")

    if len(columns) != len(set(columns)):
        print("WARNING: Duplicate column names detected.")

    print(f"\nCOLUMN COUNT: {len(columns)}")
    print("\nCOLUMN NAMES:")

    for index, column in enumerate(columns, start=1):
        print(f"{index:>3}. {column}")

    # Read a small sample, preserving source values as text.
    sample = pd.read_csv(
        path,
        nrows=SAMPLE_ROWS,
        dtype=str,
        encoding="utf-8-sig",
        keep_default_na=False,
        low_memory=True,
    )

    print(f"\nSAMPLE ROWS: {len(sample)}")
    print("\nSAMPLE VALUES:")
    print(sample.to_string(index=False, max_cols=12))

    print("\nSAMPLE DATA TYPES:")
    print(sample.dtypes.to_string())

    print("\nSAMPLE MISSING/EMPTY COUNTS:")
    for column in sample.columns:
        empty_count = (sample[column] == "").sum()
        print(f"{column}: {empty_count}/{len(sample)} empty")

    return {
        "file_name": filename,
        "columns": columns,
        "column_count": len(columns),
        "sample_rows": len(sample),
        "sample_dtypes": {
            column: str(sample[column].dtype)
            for column in sample.columns
        },
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results = [inspect_file(filename) for filename in FILES]

    # Save a full column inventory for later documentation.
    inventory_path = OUTPUT_DIR / "column_inventory.csv"

    with inventory_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.writer(file)
        writer.writerow([
            "file_name", "column_position",
            "column_name", "sample_dtype"
        ])

        for result in results:
            for position, column in enumerate(
                result["columns"], start=1
            ):
                writer.writerow([
                    result["file_name"],
                    position,
                    column,
                    result["sample_dtypes"].get(
                        column, "not in sample"
                    ),
                ])

    print(f"\nColumn inventory saved to: {inventory_path}")


if __name__ == "__main__":
    main()
