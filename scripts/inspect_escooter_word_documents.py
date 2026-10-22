
from pathlib import Path

from docx import Document


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs" / "source_documents"

DOCUMENT_NAMES = [
    "severity_adjustment_guidance.docx",
    "understanding_historical_road_safety_data.docx",
]

SEARCH_TERMS = [
    "escooter",
    "e-scooter",
    "e scooter",
    "casualty",
    "introduced",
    "2025",
]


def main():
    total_matches = 0

    for document_name in DOCUMENT_NAMES:
        file_path = DOCS_DIR / document_name

        print("\n" + "=" * 75)
        print(f"DOCUMENT: {document_name}")
        print("=" * 75)

        if not file_path.exists():
            print(f"WARNING: File not found: {file_path}")
            continue

        document = Document(file_path)
        document_matches = 0

        for paragraph_number, paragraph in enumerate(
            document.paragraphs, start=1
        ):
            text = paragraph.text.strip()

            if not text:
                continue

            if any(term in text.lower() for term in SEARCH_TERMS):
                print(f"\nParagraph {paragraph_number}:")
                print(text)
                document_matches += 1

        for table_number, table in enumerate(document.tables, start=1):
            for row_number, row in enumerate(table.rows, start=1):
                cells = [
                    cell.text.strip()
                    for cell in row.cells
                ]
                text = " | ".join(cells)

                if any(term in text.lower() for term in SEARCH_TERMS):
                    print(
                        f"\nTable {table_number}, row {row_number}:"
                    )
                    print(text)
                    document_matches += 1

        print(f"\nMatches in this document: {document_matches}")
        total_matches += document_matches

    print("\n" + "=" * 75)
    print(f"TOTAL MATCHES: {total_matches}")
    print("A keyword match is not necessarily evidence about the flag.")


if __name__ == "__main__":
    main()
