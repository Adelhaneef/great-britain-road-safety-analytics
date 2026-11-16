from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def inspect_csv(file_path: Path) -> None:
    """Inspect a CSV without modifying the source file."""

    print("\n" + "=" * 80)
    print(f"FILE: {file_path.name}")
    print("=" * 80)

    try:
        # Read values as strings so identifiers and category codes
        # are not accidentally converted to numbers.
        df = pd.read_csv(
            file_path,
            dtype=str,
            keep_default_na=False,
            low_memory=False,
        )

    except Exception as exc:
        print(f"ERROR: Could not read file: {exc}")
        return

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")

    print("\nColumn names:")
    for column in df.columns:
        print(f"  - {column}")

    print("\nFirst three rows:")
    print(df.head(3).to_string(index=False))

    print("\nCompletely blank values by column:")

    blank_counts = (
        df.apply(lambda column: column.astype(str).str.strip().eq("").sum())
    )

    columns_with_blanks = blank_counts[blank_counts > 0]

    if columns_with_blanks.empty:
        print("  No blank strings found.")
    else:
        print(columns_with_blanks.to_string())

    print("\nExact duplicate rows:")
    print(int(df.duplicated().sum()))


def main() -> None:
    if not RAW_DIR.exists():
        raise FileNotFoundError(
            f"Raw data directory not found: {RAW_DIR}"
        )

    files = sorted(RAW_DIR.glob("*.csv"))

    if not files:
        raise FileNotFoundError(
            f"No CSV files found in {RAW_DIR}"
        )

    print(f"Project root: {PROJECT_ROOT}")
    print(f"Raw data directory: {RAW_DIR}")
    print(f"CSV files found: {len(files)}")

    for file_path in files:
        inspect_csv(file_path)

    print("\n" + "=" * 80)
    print("INPUT INSPECTION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()