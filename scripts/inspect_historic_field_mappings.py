
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKBOOK_PATH = (
    PROJECT_ROOT
    / "docs"
    / "source_documents"
    / "road_safety_data_guide.xlsx"
)
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"
OUTPUT_PATH = OUTPUT_DIR / "historic_field_mapping_review.csv"

SEARCH_TERMS = (
    "junction",
    "pedestrian",
    "crossing",
)


def main():
    if not WORKBOOK_PATH.exists():
        print(f"ERROR: Workbook not found: {WORKBOOK_PATH}")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    sheets = pd.read_excel(
        WORKBOOK_PATH,
        sheet_name=None,
        dtype=str,
    )

    print("=" * 70)
    print("HISTORIC FIELD MAPPING INVESTIGATION")
    print("=" * 70)
    print(f"Workbook: {WORKBOOK_PATH}")
    print(f"Sheets found: {', '.join(sheets.keys())}")

    all_matches = []

    for sheet_name, df in sheets.items():
        print(f"\n{'=' * 70}")
        print(f"SHEET: {sheet_name}")
        print("=" * 70)
        print("Columns:")
        print(list(df.columns))

        searchable = df.fillna("").astype(str)

        mask = searchable.apply(
            lambda row: row.str.contains(
                "|".join(SEARCH_TERMS),
                case=False,
                regex=True,
                na=False,
            ).any(),
            axis=1,
        )

        matches = df.loc[mask]

        print(f"Matching rows found: {len(matches)}")

        for index, row in matches.iterrows():
            # Excel row number assumes the first row contains headers.
            excel_row = index + 2

            result = {
                "sheet_name": sheet_name,
                "excel_row": excel_row,
            }

            result.update(row.to_dict())
            all_matches.append(result)

            print(f"\nExcel row {excel_row}:")
            for column, value in row.items():
                if pd.notna(value) and str(value).strip():
                    print(f"  {column}: {value}")

    if all_matches:
        report = pd.DataFrame(all_matches)
        report.to_csv(OUTPUT_PATH, index=False)

        print(f"\nReport saved to: {OUTPUT_PATH}")
        print(f"Total matching rows: {len(report)}")
    else:
        print(
            "\nNo matching rows were found. "
            "The workbook layout or terminology may require manual inspection."
        )


if __name__ == "__main__":
    main()
