import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"

FILE_GROUPS = {
    "collisions": [
        "collisions_2023.csv",
        "collisions_2024.csv",
        "collisions_2025.csv",
    ],
    "casualties": [
        "casualties_2023.csv",
        "casualties_2024.csv",
        "casualties_2025.csv",
    ],
}


def read_columns(filename: str) -> list[str]:
    path = RAW_DIR / filename

    if not path.is_file():
        raise FileNotFoundError(f"Missing file: {path}")

    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        columns = next(csv.reader(file), None)

    if not columns:
        raise ValueError(f"Missing header: {filename}")

    return columns


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "schema_comparison.csv"

    output_rows = []

    for group_name, filenames in FILE_GROUPS.items():
        schemas = {
            filename: read_columns(filename)
            for filename in filenames
        }

        all_columns = set().union(
            *(set(columns) for columns in schemas.values())
        )

        common_columns = set.intersection(
            *(set(columns) for columns in schemas.values())
        )

        print("\n" + "=" * 70)
        print(f"SCHEMA GROUP: {group_name}")
        print(f"Columns in every year: {len(common_columns)}")
        print(f"Columns across all years: {len(all_columns)}")

        for filename, columns in schemas.items():
            print(f"\n{filename}: {len(columns)} columns")
            print("Columns missing from this year:")

            missing = sorted(all_columns - set(columns))
            print(missing if missing else "None")

            print("Columns present in this year but not every year:")
            added_or_year_specific = sorted(
                set(columns) - common_columns
            )
            print(
                added_or_year_specific
                if added_or_year_specific
                else "None"
            )

            for column in sorted(all_columns):
                output_rows.append({
                    "file_group": group_name,
                    "file_name": filename,
                    "column_name": column,
                    "present": column in columns,
                    "column_position": (
                        columns.index(column) + 1
                        if column in columns else ""
                    ),
                    "in_every_year": column in common_columns,
                })

        print("\nColumn order comparison:")
        first = filenames[0]
        for filename in filenames[1:]:
            if schemas[first] == schemas[filename]:
                print(f"{first} and {filename}: identical order")
            else:
                print(f"{first} and {filename}: order/schema differs")

    with output_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        fieldnames = [
            "file_group", "file_name", "column_name",
            "present", "column_position", "in_every_year"
        ]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"\nSaved comparison to: {output_path}")


if __name__ == "__main__":
    main()
