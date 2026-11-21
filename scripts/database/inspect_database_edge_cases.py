
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"

FILES = {
    "collisions": DATA / "collisions_clean.csv",
    "casualties": DATA / "casualties_clean.csv"
}


def inspect(entity, path):

    df = pd.read_csv(path, low_memory=False)

    print("\n" + "=" * 75)
    print(entity.upper())
    print("=" * 75)

    # 1. Completely empty columns
    print("\n1. COMPLETELY EMPTY COLUMNS")

    empty = df.columns[df.isna().all()].tolist()
    print(empty if empty else "None")

    # 2. Object/string column lengths
    print("\n2. STRING COLUMN LENGTHS")

    for col in df.select_dtypes(include=["object"]).columns:

        lengths = df[col].dropna().astype(str).str.len()

        print(
            f"{col}: "
            f"max_length={lengths.max() if len(lengths) else 0}, "
            f"nulls={df[col].isna().sum()}"
        )

    # 3. Boolean-like columns
    print("\n3. BOOLEAN-LIKE COLUMN VALUES")

    for col in df.columns:

        values = set(df[col].dropna().unique().tolist())

        if (
            df[col].dtype == bool
            or values.issubset({True, False, 0, 1})
        ):

            print(f"\n{col}")
            print(df[col].value_counts(dropna=False).to_string())

    # 4. Date and time formats
    print("\n4. DATE AND TIME INSPECTION")

    for col in ["date", "time"]:

        if col in df.columns:

            print(f"\n{col}")
            print(df[col].head(10).tolist())
            print("Unique formats / values:", df[col].nunique())

    # 5. Lineage uniqueness
    print("\n5. SOURCE LINEAGE")

    lineage = ["source_year", "source_file", "source_row_number"]

    if all(col in df.columns for col in lineage):

        print(
            "Missing lineage values:",
            df[lineage].isna().sum().sum()
        )

        print(
            "Duplicate lineage combinations:",
            df.duplicated(subset=lineage).sum()
        )

    # 6. Specific suspicious fields
    print("\n6. SPECIAL FIELD INSPECTION")

    for col in [
        "local_authority_district",
        "coordinates_within_approximate_gb_bounds",
        "date_field_found",
        "date_parse_failed",
        "date_year_mismatch"
    ]:

        if col in df.columns:

            print(f"\n{col}")
            print(df[col].value_counts(dropna=False).to_string())


def main():

    for entity, path in FILES.items():
        inspect(entity, path)

    print("\nEDGE CASE INSPECTION COMPLETE")


if __name__ == "__main__":
    main()
