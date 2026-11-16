from pathlib import Path
import re

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_c"

COLLISION_KEY = "collision_index"
CASUALTY_COLLISION_KEY = "collision_index"
CASUALTY_REFERENCE_KEY = "casualty_reference"

DATE_CANDIDATES = [
    "collision_date",
    "date",
]

LATITUDE_CANDIDATES = [
    "latitude",
]

LONGITUDE_CANDIDATES = [
    "longitude",
]

GB_LAT_MIN = 49.5
GB_LAT_MAX = 61.0
GB_LON_MIN = -8.5
GB_LON_MAX = 2.5


def normalise_column_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")


def find_column(df: pd.DataFrame, candidates: list[str]):
    lookup = {
        normalise_column_name(column): column
        for column in df.columns
    }

    for candidate in candidates:
        key = normalise_column_name(candidate)

        if key in lookup:
            return lookup[key]

    return None


def identify_year(file_name: str) -> int:
    match = re.search(r"(20\d{2})", file_name)

    if not match:
        raise ValueError(
            f"Could not determine source year from file name: {file_name}"
        )

    return int(match.group(1))


def identify_entity(file_name: str) -> str:
    name = file_name.lower()

    if "collision" in name:
        return "collision"

    if "casualt" in name:
        return "casualty"

    return "unknown"


def read_source(path: Path) -> pd.DataFrame:
    return pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        low_memory=False,
    )


def add_lineage(
    df: pd.DataFrame,
    source_file: str,
    source_year: int,
) -> pd.DataFrame:
    """Add enough information to trace each row back to its source."""

    result = df.copy()

    result["source_year"] = source_year
    result["source_file"] = source_file

    # CSV data rows begin at row 2 because row 1 is the header.
    # This number identifies the original data-row position.
    result["source_row_number"] = range(2, len(result) + 2)

    return result


def standardise_text(df: pd.DataFrame) -> pd.DataFrame:
    """
    Trim leading and trailing whitespace from text fields.

    Empty strings are preserved as empty strings in this initial
    version. We do not automatically replace documented missing
    codes with nulls.
    """

    result = df.copy()

    for column in result.columns:
        result[column] = result[column].map(
            lambda value: (
                value.strip()
                if isinstance(value, str)
                else value
            )
        )

    return result


def add_date_quality_flags(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add date-quality flags using the verified DD/MM/YYYY format.

    The original source date column remains unchanged.
    Invalid nonblank dates and dates outside the source year are
    flagged rather than silently corrected or removed.
    """

    result = df.copy()
    date_column = find_column(result, DATE_CANDIDATES)

    if date_column is None:
        result["date_field_found"] = False
        result["date_parse_failed"] = pd.NA
        result["date_year_mismatch"] = pd.NA
        return result

    result["date_field_found"] = True

    raw_dates = result[date_column].astype("string").str.strip()
    nonblank = raw_dates.ne("")

    # Explicit format verified against the raw collision files.
    parsed = pd.to_datetime(
        raw_dates.where(nonblank),
        format="%d/%m/%Y",
        errors="coerce",
    )

    result["date_parse_failed"] = (
        nonblank & parsed.isna()
    ).astype("boolean")

    source_year = pd.to_numeric(
        result["source_year"],
        errors="coerce",
    )

    result["date_year_mismatch"] = (
        parsed.notna()
        & parsed.dt.year.ne(source_year)
    ).astype("boolean")

    return result


def add_coordinate_quality_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Add coordinate validity flags without deleting coordinates."""

    result = df.copy()

    lat_column = find_column(result, LATITUDE_CANDIDATES)
    lon_column = find_column(result, LONGITUDE_CANDIDATES)

    if lat_column is None or lon_column is None:
        result["coordinate_fields_found"] = False
        result["coordinates_complete"] = pd.NA
        result["coordinates_numeric"] = pd.NA
        result["coordinates_within_approximate_gb_bounds"] = pd.NA
        return result

    result["coordinate_fields_found"] = True

    lat = pd.to_numeric(
        result[lat_column].replace("", pd.NA),
        errors="coerce",
    )

    lon = pd.to_numeric(
        result[lon_column].replace("", pd.NA),
        errors="coerce",
    )

    complete = lat.notna() & lon.notna()

    numeric = (
        lat.between(-90, 90)
        & lon.between(-180, 180)
    )

    within_gb = (
        lat.between(GB_LAT_MIN, GB_LAT_MAX)
        & lon.between(GB_LON_MIN, GB_LON_MAX)
    )

    result["coordinates_complete"] = complete.astype("boolean")

    result["coordinates_numeric"] = (
        complete & numeric
    ).astype("boolean")

    result["coordinates_within_approximate_gb_bounds"] = (
        within_gb.where(complete & numeric, pd.NA)
        .astype("boolean")
    )

    return result


def load_entity(entity: str) -> tuple[pd.DataFrame, list[dict]]:
    paths = sorted(
        path
        for path in RAW_DIR.glob("*.csv")
        if identify_entity(path.name) == entity
    )

    if not paths:
        raise FileNotFoundError(
            f"No source files found for entity: {entity}"
        )

    frames = []
    row_counts = []
    expected_columns = None

    for path in paths:
        print(f"Reading {path.name} ...")

        df = read_source(path)

        if df.empty:
            print(f"WARNING: {path.name} contains no data rows.")

        actual_columns = list(df.columns)

        if expected_columns is None:
            expected_columns = actual_columns

        elif actual_columns != expected_columns:
            raise ValueError(
                f"Schema mismatch for {path.name}.\n"
                "The column names or ordering differ from the first "
                f"{entity} file.\n"
                f"Expected: {expected_columns}\n"
                f"Actual:   {actual_columns}\n"
                "Resolve the schema difference explicitly before "
                "combining these files."
            )

        source_year = identify_year(path.name)

        df = standardise_text(df)

        df = add_lineage(
            df,
            source_file=path.name,
            source_year=source_year,
        )

        df = add_date_quality_flags(df)

        if entity == "collision":
            df = add_coordinate_quality_flags(df)

        frames.append(df)

        row_counts.append(
            {
                "entity": entity,
                "source_file": path.name,
                "source_year": source_year,
                "source_rows": len(df),
                "prepared_rows": len(df),
                "excluded_rows": 0,
                "exclusion_reason": "",
            }
        )

    combined = pd.concat(
        frames,
        ignore_index=True,
        sort=False,
    )

    # Explicitly preserve source identifiers as strings.
    key_columns = (
        [COLLISION_KEY]
        if entity == "collision"
        else [
            CASUALTY_COLLISION_KEY,
            CASUALTY_REFERENCE_KEY,
        ]
    )

    for column in key_columns:
        if column in combined.columns:
            combined[column] = combined[column].astype("string")

    return combined, row_counts


def validate_relationships(
    collisions: pd.DataFrame,
    casualties: pd.DataFrame,
) -> None:
    """
    Validate collision and casualty keys and their relationship.

    Stops preparation if key integrity or linkage checks fail.
    No records are deleted or modified.
    """

    print("\n" + "=" * 70)
    print("KEY AND RELATIONSHIP VALIDATION")
    print("=" * 70)

    required_collision_columns = [COLLISION_KEY]
    required_casualty_columns = [
        CASUALTY_COLLISION_KEY,
        CASUALTY_REFERENCE_KEY,
    ]

    # Check required columns exist.
    for column in required_collision_columns:
        if column not in collisions.columns:
            raise ValueError(
                f"Collision dataset is missing required column: {column}"
            )

    for column in required_casualty_columns:
        if column not in casualties.columns:
            raise ValueError(
                f"Casualty dataset is missing required column: {column}"
            )

    # Check collision identifiers.
    blank_collision_keys = (
        collisions[COLLISION_KEY].isna()
        | collisions[COLLISION_KEY].astype("string").str.strip().eq("")
    ).sum()

    duplicate_collision_keys = (
        collisions[COLLISION_KEY].duplicated().sum()
    )

    # Check casualty identifiers.
    blank_casualty_collision_keys = (
        casualties[CASUALTY_COLLISION_KEY].isna()
        | casualties[CASUALTY_COLLISION_KEY]
        .astype("string").str.strip().eq("")
    ).sum()

    blank_casualty_references = (
        casualties[CASUALTY_REFERENCE_KEY].isna()
        | casualties[CASUALTY_REFERENCE_KEY]
        .astype("string").str.strip().eq("")
    ).sum()

    duplicate_casualty_keys = casualties.duplicated(
        [
            CASUALTY_COLLISION_KEY,
            CASUALTY_REFERENCE_KEY,
        ]
    ).sum()

    # Compare collision identifiers between the two datasets.
    collision_ids = set(
        collisions[COLLISION_KEY].dropna().astype(str)
    )

    casualty_collision_ids = set(
        casualties[CASUALTY_COLLISION_KEY].dropna().astype(str)
    )

    orphan_casualty_ids = (
        casualty_collision_ids - collision_ids
    )

    collisions_without_casualties = (
        collision_ids - casualty_collision_ids
    )

    checks = {
        "Blank collision identifiers": blank_collision_keys,
        "Duplicate collision identifiers": duplicate_collision_keys,
        "Blank casualty collision identifiers": blank_casualty_collision_keys,
        "Blank casualty references": blank_casualty_references,
        "Duplicate casualty composite keys": duplicate_casualty_keys,
        "Orphan casualty collision IDs": len(orphan_casualty_ids),
        "Collisions without casualties": len(collisions_without_casualties),
    }

    print(f"Collision records: {len(collisions):,}")
    print(f"Casualty records: {len(casualties):,}\n")

    for check_name, issue_count in checks.items():
        status = "PASS" if issue_count == 0 else "FAIL"
        print(f"{check_name}: {issue_count:,} [{status}]")

    failed_checks = {
        name: count
        for name, count in checks.items()
        if count > 0
    }

    if failed_checks:
        raise ValueError(
            "\nKey or relationship validation failed. "
            "Prepared files have not been written.\n"
            f"Failures: {failed_checks}"
        )

    print("\nALL KEY AND RELATIONSHIP CHECKS PASSED.")


def validate_severity(
    collisions: pd.DataFrame,
    casualties: pd.DataFrame,
    tolerance: float = 0.001,
) -> None:
    """
    Validate reported severity, injury-based indicators,
    and severity-adjustment probabilities.

    No records are modified or deleted.
    Stops preparation if any severity checks fail.
    """

    print("\n" + "=" * 70)
    print("SEVERITY VALIDATION")
    print("=" * 70)

    datasets = {
        "Collisions": {
            "data": collisions,
            "severity": "collision_severity",
            "injury_based": "collision_injury_based",
            "serious": "collision_adjusted_severity_serious",
            "slight": "collision_adjusted_severity_slight",
        },
        "Casualties": {
            "data": casualties,
            "severity": "casualty_severity",
            "injury_based": "casualty_injury_based",
            "serious": "casualty_adjusted_severity_serious",
            "slight": "casualty_adjusted_severity_slight",
        },
    }

    all_checks = {}

    for dataset_name, config in datasets.items():

        df = config["data"]

        required_columns = [
            config["severity"],
            config["injury_based"],
            config["serious"],
            config["slight"],
        ]

        # Confirm that all required fields exist.
        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"{dataset_name} dataset is missing severity "
                f"columns: {missing_columns}"
            )

        # Convert values temporarily for validation.
        # Original prepared data remains unchanged.
        severity = pd.to_numeric(
            df[config["severity"]].replace("", pd.NA),
            errors="coerce",
        )

        injury_based = pd.to_numeric(
            df[config["injury_based"]].replace("", pd.NA),
            errors="coerce",
        )

        serious = pd.to_numeric(
            df[config["serious"]].replace("", pd.NA),
            errors="coerce",
        )

        slight = pd.to_numeric(
            df[config["slight"]].replace("", pd.NA),
            errors="coerce",
        )

        # Check 1: Reported severity must be 1, 2, or 3.
        invalid_severity = (
            severity.isna() | ~severity.isin([1, 2, 3])
        ).sum()

        # Check 2: Injury-based indicator must be 0 or 1.
        invalid_injury_based = (
            injury_based.isna()
            | ~injury_based.isin([0, 1])
        ).sum()

        # Check 3: Adjusted probabilities must be numeric
        # and between 0 and 1.
        invalid_serious = (
            serious.isna() | ~serious.between(0, 1)
        ).sum()

        invalid_slight = (
            slight.isna() | ~slight.between(0, 1)
        ).sum()

        invalid_probabilities = (
            invalid_serious + invalid_slight
        )

        # Check 4: Fatal records must have zero adjusted
        # serious and slight probabilities.
        fatal = severity.eq(1)

        fatal_nonzero_probabilities = (
            fatal
            & (
                serious.abs().gt(1e-12)
                | slight.abs().gt(1e-12)
            )
        ).sum()

        # Check 5: Nonfatal probability pairs must sum
        # to approximately 1.
        nonfatal = severity.isin([2, 3])

        probability_sum = serious + slight

        invalid_nonfatal_sums = (
            nonfatal
            & (
                probability_sum.lt(1 - tolerance)
                | probability_sum.gt(1 + tolerance)
            )
        ).sum()

        dataset_checks = {
            f"{dataset_name} - Invalid reported severity":
                int(invalid_severity),

            f"{dataset_name} - Invalid injury-based indicators":
                int(invalid_injury_based),

            f"{dataset_name} - Invalid adjusted probabilities":
                int(invalid_probabilities),

            f"{dataset_name} - Fatal records with nonzero probabilities":
                int(fatal_nonzero_probabilities),

            f"{dataset_name} - Nonfatal probability sums outside tolerance":
                int(invalid_nonfatal_sums),
        }

        all_checks.update(dataset_checks)

    print(f"Probability sum tolerance: {1 - tolerance:.3f} to "
          f"{1 + tolerance:.3f}\n")

    for check_name, issue_count in all_checks.items():
        status = "PASS" if issue_count == 0 else "FAIL"

        print(
            f"{check_name}: {issue_count:,} [{status}]"
        )

    failed_checks = {
        name: count
        for name, count in all_checks.items()
        if count > 0
    }

    if failed_checks:
        raise ValueError(
            "\nSeverity validation failed. "
            "Prepared files have not been written.\n"
            f"Failures: {failed_checks}"
        )

    print("\nALL SEVERITY CHECKS PASSED.")

def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("PHASE C DATA PREPARATION")
    print("=" * 70)

    collisions, collision_counts = load_entity("collision")
    casualties, casualty_counts = load_entity("casualty")

    validate_relationships(collisions, casualties)
    validate_severity(collisions, casualties)

    collision_output = PROCESSED_DIR / "collisions_clean.csv"
    casualty_output = PROCESSED_DIR / "casualties_clean.csv"

    collisions.to_csv(
        collision_output,
        index=False,
        encoding="utf-8",
    )

    casualties.to_csv(
        casualty_output,
        index=False,
        encoding="utf-8",
    )

    row_counts = collision_counts + casualty_counts

    row_count_path = PROJECT_ROOT / "docs" / "row_count_log.csv"

    pd.DataFrame(row_counts).to_csv(
        row_count_path,
        index=False,
        encoding="utf-8",
    )

    print("\nPreparation summary:")
    print(f"Collision rows prepared: {len(collisions):,}")
    print(f"Casualty rows prepared:  {len(casualties):,}")

    print("\nOutput files:")
    print(collision_output)
    print(casualty_output)
    print(row_count_path)

    print("\nNo rows were excluded by this initial pipeline.")
    print("No duplicate candidates or orphan casualties were deleted.")
    print("Code-label mappings have not been invented.")
    print("\nPHASE C PREPARATION COMPLETE")


if __name__ == "__main__":
    main()