
import csv
import hashlib
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = PROJECT_ROOT / "docs" / "source_manifest.csv"
OUTPUT_FILE = PROJECT_ROOT / "docs" / "source_manifest_verified.csv"

RAW_DIR = PROJECT_ROOT / "data" / "raw"
DOCS_DIR = PROJECT_ROOT / "docs" / "source_documents"


def sha256_file(path: Path) -> str:
    """Calculate a file's SHA-256 hash without loading it all into RAM."""
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def find_source_file(filename: str) -> Path:
    """Find a source file in its expected project folder."""
    if filename.endswith(".csv") and filename not in {
        "source_manifest.csv"
    }:
        path = RAW_DIR / filename
    else:
        path = DOCS_DIR / filename

    if not path.is_file():
        raise FileNotFoundError(
            f"Missing file: {path}\n"
            "Check the filename and download location."
        )

    return path


def main():
    if not CONFIG_FILE.is_file():
        raise FileNotFoundError(f"Missing manifest: {CONFIG_FILE}")

    with CONFIG_FILE.open(
        "r", newline="", encoding="utf-8-sig"
    ) as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError("The source manifest has no entries.")

    output_rows = []
    seen_names = set()

    for row in rows:
        filename = row["file_name"].strip()
        source_url = row["source_url"].strip()
        download_date = row["download_date"].strip()

        if filename in seen_names:
            raise ValueError(f"Duplicate manifest entry: {filename}")
        seen_names.add(filename)

        if not source_url.startswith("https://"):
            raise ValueError(f"Invalid source URL for {filename}")

        try:
            date.fromisoformat(download_date)
        except ValueError as exc:
            raise ValueError(
                f"Enter a real download date for {filename}: YYYY-MM-DD"
            ) from exc

        path = find_source_file(filename)

        output_rows.append({
            "file_name": filename,
            "source_url": source_url,
            "download_date": download_date,
            "file_size_bytes": path.stat().st_size,
            "file_size_mib": round(
                path.stat().st_size / (1024 ** 2), 3
            ),
            "sha256": sha256_file(path),
        })

    fieldnames = [
        "file_name",
        "source_url",
        "download_date",
        "file_size_bytes",
        "file_size_mib",
        "sha256",
    ]

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"Manifest created: {OUTPUT_FILE}")
    print(f"Files verified: {len(output_rows)}")

    for row in output_rows:
        print(
            f"{row['file_name']}: "
            f"{row['file_size_mib']} MiB | "
            f"SHA-256: {row['sha256']}"
        )


if __name__ == "__main__":
    main()
