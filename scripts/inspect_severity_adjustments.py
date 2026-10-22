
from pathlib import Path

import pandas as pd
from docx import Document


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DOCS_DIR = PROJECT_ROOT / "docs" / "source_documents"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_b"

GUIDANCE_PATH = DOCS_DIR / "severity_adjustment_guidance.docx"
GUIDANCE_OUTPUT = OUTPUT_DIR / "severity_adjustment_guidance_extract.txt"
SUMMARY_OUTPUT = OUTPUT_DIR / "severity_adjustment_value_summary.csv"
COUNTS_OUTPUT = OUTPUT_DIR / "severity_adjustment_value_counts.csv"

FIELDS_BY_FILE_TYPE = {
    "collisions": [
        "collision_adjusted_severity_serious",
        "collision_adjusted_severity_slight",
    ],
    "casualties": [
        "casualty_adjusted_severity_serious",
        "casualty_adjusted_severity_slight",
    ],
}


def extract_guidance():
    if not GUIDANCE_PATH.exists():
        print(f"WARNING: Guidance document not found: {GUIDANCE_PATH}")
        return

    document = Document(GUIDANCE_PATH)
    sections = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            sections.append(text)

    for table_number, table in enumerate(document.tables, start=1):
        sections.append(f"\n[TABLE {table_number}]")

        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            sections.append(" | ".join(cells))

    full_text = "\n".join(sections)
    GUIDANCE_OUTPUT.write_text(full_text, encoding="utf-8")

    print("\n" + "=" * 70)
    print("SEVERITY-ADJUSTMENT GUIDANCE")
    print("=" * 70)
    print(f"Full text saved to: {GUIDANCE_OUTPUT}")

    keywords = (
        "adjust",
        "severity",
        "serious",
        "slight",
        "collision",
        "casualty",
        "weight",
        "factor",
        "ratio",
        "probability",
        "estimate",
    )

    print("\nRelevant paragraphs and table rows:")

    for line in sections:
        if any(word in line.lower() for word in keywords):
            print(f"\n{line}")


def inspect_values():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    summary_rows = []
    count_rows = []

    for file_type, fields in FIELDS_BY_FILE_TYPE.items():
        for year in [2023, 2024, 2025]:
            file_path = RAW_DIR / f"{file_type}_{year}.csv"

            if not file_path.exists():
                print(f"WARNING: File not found: {file_path}")
                continue

            df = pd.read_csv(file_path, dtype=str, low_memory=False)
            print(f"\nInspecting {file_path.name}: {len(df):,} rows")

            for field in fields:
                if field not in df.columns:
                    print(f"  Field not present: {field}")
                    continue

                original = df[field].fillna("").str.strip()
                nonblank = original.ne("")
                numeric = pd.to_numeric(
                    original.where(nonblank),
                    errors="coerce",
                )
                numeric_valid = numeric.notna()

                summary_rows.append(
                    {
                        "file_name": file_path.name,
                        "year": year,
                        "field_name": field,
                        "total_rows": len(df),
                        "blank_values": int((~nonblank).sum()),
                        "nonblank_values": int(nonblank.sum()),
                        "non_numeric_nonblank_values": int(
                            (nonblank & ~numeric_valid).sum()
                        ),
                        "distinct_nonblank_values": int(
                            original[nonblank].nunique()
                        ),
                        "minimum_numeric_value": (
                            numeric.min() if numeric_valid.any() else None
                        ),
                        "maximum_numeric_value": (
                            numeric.max() if numeric_valid.any() else None
                        ),
                    }
                )

                counts = original[nonblank].value_counts()

                for value, count in counts.items():
                    count_rows.append(
                        {
                            "file_name": file_path.name,
                            "year": year,
                            "field_name": field,
                            "value": value,
                            "count": int(count),
                            "percentage_of_file": round(
                                count / len(df) * 100, 4
                            ) if len(df) else 0,
                        }
                    )

                print(
                    f"  {field}: "
                    f"{original[nonblank].nunique()} distinct values; "
                    f"{int((~nonblank).sum())} blanks"
                )

                if numeric_valid.any():
                    print(
                        f"    Numeric range: "
                        f"{numeric.min()} to {numeric.max()}"
                    )

    if summary_rows:
        pd.DataFrame(summary_rows).to_csv(
            SUMMARY_OUTPUT, index=False
        )
        print(f"\nSummary saved to: {SUMMARY_OUTPUT}")

    if count_rows:
        pd.DataFrame(count_rows).to_csv(
            COUNTS_OUTPUT, index=False
        )
        print(f"Value counts saved to: {COUNTS_OUTPUT}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("SEVERITY-ADJUSTMENT INVESTIGATION")
    print("=" * 70)

    extract_guidance()
    inspect_values()

    print("\nInvestigation finished.")
    print("No source CSV or guidance document was modified.")


if __name__ == "__main__":
    main()
