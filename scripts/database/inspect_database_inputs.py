
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_d"

FILES = {
    "collisions": PROCESSED_DIR / "collisions_clean.csv",
    "casualties": PROCESSED_DIR / "casualties_clean.csv",
}


def inspect_file(entity, file_path):

    print("\n" + "=" * 80)
    print(f"INSPECTING: {entity.upper()}")
    print("=" * 80)

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    df = pd.read_csv(
        file_path,
        low_memory=False
    )

    print(f"\nFile: {file_path.name}")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Exact duplicate rows: {df.duplicated().sum():,}")

    print("\nCOLUMN NAMES AND DATA TYPES")

    for column in df.columns:
        print(
            f"{column:<55} "
            f"{str(df[column].dtype):<12}"
        )

    print("\nMISSING VALUES")

    missing = df.isna().sum()

    for column, count in missing.items():
        if count > 0:
            print(f"{column}: {count:,}")

    if missing.sum() == 0:
        print("No missing values detected.")

    print("\nUNIQUE VALUES")

    for column in df.columns:
        print(
            f"{column:<55} "
            f"{df[column].nunique(dropna=True):,}"
        )

    print("\nNUMERIC RANGES")

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:
        print(
            f"{column:<55} "
            f"min={df[column].min()}, "
            f"max={df[column].max()}"
        )

    print("\nKEY CHECKS")

    if "collision_index" in df.columns:

        print(
            "collision_index nulls:",
            df["collision_index"].isna().sum()
        )

        print(
            "collision_index unique:",
            df["collision_index"].nunique()
        )

        print(
            "collision_index duplicates:",
            df["collision_index"].duplicated().sum()
        )

    if (
        "collision_index" in df.columns
        and "casualty_reference" in df.columns
    ):

        duplicate_pairs = df.duplicated(
            subset=[
                "collision_index",
                "casualty_reference"
            ]
        ).sum()

        print(
            "Duplicate casualty key pairs:",
            duplicate_pairs
        )

    print("\nFIRST FIVE RECORDS")

    print(df.head().to_string(index=False))

    return df


def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    all_profiles = []

    for entity, file_path in FILES.items():

        df = inspect_file(
            entity,
            file_path
        )

        for column in df.columns:

            series = df[column]

            all_profiles.append({
                "entity": entity,
                "column": column,
                "pandas_dtype": str(series.dtype),
                "row_count": len(df),
                "missing_count": int(series.isna().sum()),
                "missing_percentage": (
                    series.isna().mean() * 100
                ),
                "unique_values": int(
                    series.nunique(dropna=True)
                ),
                "minimum": (
                    str(series.min())
                    if pd.api.types.is_numeric_dtype(series)
                    else None
                ),
                "maximum": (
                    str(series.max())
                    if pd.api.types.is_numeric_dtype(series)
                    else None
                ),
            })

    profile = pd.DataFrame(all_profiles)

    output_file = (
        OUTPUT_DIR / "input_schema_profile.csv"
    )

    profile.to_csv(
        output_file,
        index=False,
        encoding="utf-8"
    )

    print("\n" + "=" * 80)
    print("INPUT INSPECTION COMPLETE")
    print("=" * 80)

    print(f"\nSchema profile saved to:\n{output_file}")


if __name__ == "__main__":
    main()
