
from pathlib import Path

from openpyxl import load_workbook


PROJECT_ROOT = Path(__file__).resolve().parent.parent
GUIDE_PATH = (
    PROJECT_ROOT
    / "docs"
    / "source_documents"
    / "road_safety_data_guide.xlsx"
)

SEARCH_TERMS = ["escooter", "e-scooter", "scooter"]


def main():
    if not GUIDE_PATH.exists():
        print(f"ERROR: Workbook not found: {GUIDE_PATH}")
        return

    workbook = load_workbook(
        GUIDE_PATH,
        read_only=True,
        data_only=True,
    )

    matches_found = 0

    for sheet in workbook.worksheets:
        print(f"\nSearching sheet: {sheet.title}")

        for row in sheet.iter_rows():
            matching_cells = []

            for cell in row:
                if cell.value is None:
                    continue

                text = str(cell.value)

                if any(term in text.lower() for term in SEARCH_TERMS):
                    matching_cells.append(
                        f"{cell.coordinate}={text}"
                    )

            if matching_cells:
                matches_found += 1
                print(" | ".join(matching_cells))

    workbook.close()

    print("\n" + "=" * 60)
    print(f"Documentation rows with matches: {matches_found}")
    print("Use these results to check the flag's definition and introduction date.")


if __name__ == "__main__":
    main()
