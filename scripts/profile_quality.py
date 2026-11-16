from pathlib import Path
import hashlib
import re

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "phase_c"

# These are the identifier fields already examined during Phase B.
COLLISION_KEY = "collision_index"
CASUALTY_COLLISION_KEY = "collision_index"
CASUALTY_REFERENCE_KEY = "casualty_reference"

# Candidate names are used because the profiler must verify the
# actual schema before assuming a particular date or coordinate field.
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

# Approximate geographic bounds for Great Britain.
# These are plausibility checks, not a complete geographic boundary.
GB_LAT_MIN = 49.5
GB_LAT_MAX = 61.0
GB_LON_MIN = -8.5
GB_LON_MAX = 2.5


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hash of a file."""

    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def normalise_column_name(name: str) -> str:
    """Normalise a column name for matching only."""

    return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")


def find_column(df: pd.DataFrame, candidates: list[str]):
    """Find the first candidate that exists in the actual schema."""

    lookup = {
        normalise_column_name(column): column
        for column in df.columns
    }

    for candidate in candidates:
        normalised = normalise_column_name(candidate)

        if normalised in lookup:
            return lookup[normalised]

    return None


def read_source(path: Path) -> pd.DataFrame:
    """Read the source as strings and preserve blank strings."""

    return pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        low_memory=False,
    )


def identify_entity(file_name: str) -> str:
    name = file_name.lower()

    if "collision" in name:
        return "collision"

    if "casualt" in name:
        return "casualty"

    return "unknown"


def identify_year(file_name: str):
    match = re.search(r"(20\d{2})", file_name)

    if match:
        return int(match.group(1))

    return None


def is_blank(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().eq("")


def profile_file(path: Path):
    df = read_source(path)

    entity = identify_entity(path.name)
    source_year = identify_year(path.name)

    file_profile = {
        "file_name": path.name,
        "entity": entity,
        "source_year": source_year,
        "row_count": len(df),
        "column_count": len(df.columns),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "sha256": sha256_file(path),
    }

    missing_rows = []
    column_rows = []
    duplicate_rows = []
    date_rows = []
    coordinate_rows = []

    # Missing-value profile and general column profile.
    for column in df.columns:
        values = df[column].astype(str).str.strip()
        blank_mask = values.eq("")

        missing_rows.append(
            {
                "file_name": path.name,
                "column_name": column,
                "row_count": len(df),
                "blank_count": int(blank_mask.sum()),
                "blank_percent": (
                    round(blank_mask.mean() * 100, 4)
                    if len(df) else 0
                ),
                "distinct_nonblank_values": int(
                    values[~blank_mask].nunique()
                ),
            }
        )

        nonblank = values[~blank_mask]

        column_rows.append(
            {
                "file_name": path.name,
                "column_name": column,
                "distinct_nonblank_values": int(nonblank.nunique()),
                "sample_values": " | ".join(
                    nonblank.drop_duplicates().head(10).tolist()
                ),
            }
        )

    # Candidate duplicate keys.
    if entity == "collision":
        key_columns = [COLLISION_KEY]

    elif entity == "casualty":
        key_columns = [
            CASUALTY_COLLISION_KEY,
            CASUALTY_REFERENCE_KEY,
        ]

    else:
        key_columns = []

    for key in key_columns:
        if key not in df.columns:
            duplicate_rows.append(
                {
                    "file_name": path.name,
                    "check_name": f"key_exists:{key}",
                    "columns_checked": key,
                    "record_count": len(df),
                    "count": None,
                    "status": "FIELD_NOT_FOUND",
                }
            )
            continue

        blank_count = int(is_blank(df[key]).sum())

        duplicate_rows.append(
            {
                "file_name": path.name,
                "check_name": f"blank_key:{key}",
                "columns_checked": key,
                "record_count": len(df),
                "count": blank_count,
                "status": "REVIEW" if blank_count else "NO_BLANKS",
            }
        )

    if all(key in df.columns for key in key_columns) and key_columns:
        nonblank_key_mask = pd.Series(True, index=df.index)

        for key in key_columns:
            nonblank_key_mask &= ~is_blank(df[key])

        candidate_df = df.loc[nonblank_key_mask, key_columns]

        duplicate_mask = candidate_df.duplicated(
            subset=key_columns,
            keep=False,
        )

        duplicate_rows.append(
            {
                "file_name": path.name,
                "check_name": "repeated_candidate_key",
                "columns_checked": ", ".join(key_columns),
                "record_count": len(df),
                "count": int(duplicate_mask.sum()),
                "status": (
                    "REVIEW" if duplicate_mask.any()
                    else "NO_REPEATED_KEYS"
                ),
            }
        )

    # Date checks.
    date_column = find_column(df, DATE_CANDIDATES)

    if date_column is None:
        date_rows.append(
            {
                "file_name": path.name,
                "date_column": None,
                "parse_failures": None,
                "minimum_date": None,
                "maximum_date": None,
                "source_year": source_year,
                "year_mismatch_count": None,
                "status": "DATE_FIELD_NOT_FOUND",
            }
        )

    else:
        raw_dates = df[date_column].astype(str).str.strip()
        nonblank_mask = raw_dates.ne("")

        # Infer only for diagnostic profiling. The preparation step
        # will use an explicit format after it has been verified.
        parsed = pd.to_datetime(
            raw_dates.where(nonblank_mask),
            errors="coerce",
            dayfirst=True,
        )

        parse_failures = int(
            (nonblank_mask & parsed.isna()).sum()
        )

        if source_year is not None:
            mismatch_mask = (
                parsed.notna()
                & parsed.dt.year.ne(source_year)
            )
            year_mismatch_count = int(mismatch_mask.sum())
        else:
            year_mismatch_count = None

        valid_dates = parsed.dropna()

        date_rows.append(
            {
                "file_name": path.name,
                "date_column": date_column,
                "parse_failures": parse_failures,
                "minimum_date": (
                    valid_dates.min().date().isoformat()
                    if not valid_dates.empty else None
                ),
                "maximum_date": (
                    valid_dates.max().date().isoformat()
                    if not valid_dates.empty else None
                ),
                "source_year": source_year,
                "year_mismatch_count": year_mismatch_count,
                "status": "REVIEW" if (
                    parse_failures or year_mismatch_count
                ) else "NO_DETECTED_ISSUES",
            }
        )

    # Coordinate checks for collision records.
    if entity == "collision":
        lat_column = find_column(df, LATITUDE_CANDIDATES)
        lon_column = find_column(df, LONGITUDE_CANDIDATES)

        if lat_column is None or lon_column is None:
            coordinate_rows.append(
                {
                    "file_name": path.name,
                    "latitude_column": lat_column,
                    "longitude_column": lon_column,
                    "missing_latitude": None,
                    "missing_longitude": None,
                    "invalid_numeric_pairs": None,
                    "outside_approximate_gb_bounds": None,
                    "status": "COORDINATE_FIELD_NOT_FOUND",
                }
            )

        else:
            lat_raw = df[lat_column].astype(str).str.strip()
            lon_raw = df[lon_column].astype(str).str.strip()

            lat = pd.to_numeric(
                lat_raw.replace("", pd.NA),
                errors="coerce",
            )
            lon = pd.to_numeric(
                lon_raw.replace("", pd.NA),
                errors="coerce",
            )

            missing_lat = lat.isna()
            missing_lon = lon.isna()

            both_present = lat.notna() & lon.notna()

            outside_gb = both_present & (
                lat.lt(GB_LAT_MIN)
                | lat.gt(GB_LAT_MAX)
                | lon.lt(GB_LON_MIN)
                | lon.gt(GB_LON_MAX)
            )

            invalid_numeric_pairs = (
                both_present
                & (
                    ~lat.between(-90, 90)
                    | ~lon.between(-180, 180)
                )
            )

            coordinate_rows.append(
                {
                    "file_name": path.name,
                    "latitude_column": lat_column,
                    "longitude_column": lon_column,
                    "missing_latitude": int(missing_lat.sum()),
                    "missing_longitude": int(missing_lon.sum()),
                    "invalid_numeric_pairs": int(
                        invalid_numeric_pairs.sum()
                    ),
                    "outside_approximate_gb_bounds": int(
                        outside_gb.sum()
                    ),
                    "status": "REVIEW" if (
                        missing_lat.any()
                        or missing_lon.any()
                        or invalid_numeric_pairs.any()
                        or outside_gb.any()
                    ) else "NO_DETECTED_ISSUES",
                }
            )

    return (
        file_profile,
        missing_rows,
        column_rows,
        duplicate_rows,
        date_rows,
        coordinate_rows,
        df,
    )


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    files = sorted(RAW_DIR.glob("*.csv"))

    if not files:
        raise FileNotFoundError(
            f"No CSV files found in: {RAW_DIR}"
        )

    file_profiles = []
    missing_records = []
    column_records = []
    duplicate_records = []
    date_records = []
    coordinate_records = []

    collision_ids_by_year = set()
    casualty_collision_ids = set()

    for path in files:
        print(f"Profiling {path.name} ...")

        (
            file_profile,
            missing_rows,
            column_rows,
            duplicate_rows,
            date_rows,
            coordinate_rows,
            df,
        ) = profile_file(path)

        file_profiles.append(file_profile)
        missing_records.extend(missing_rows)
        column_records.extend(column_rows)
        duplicate_records.extend(duplicate_rows)
        date_records.extend(date_rows)
        coordinate_records.extend(coordinate_rows)

        entity = identify_entity(path.name)

        if entity == "collision" and COLLISION_KEY in df.columns:
            values = df[COLLISION_KEY].astype(str).str.strip()
            collision_ids_by_year.update(
                values[values.ne("")].tolist()
            )

        elif (
            entity == "casualty"
            and CASUALTY_COLLISION_KEY in df.columns
        ):
            values = (
                df[CASUALTY_COLLISION_KEY]
                .astype(str)
                .str.strip()
            )
            casualty_collision_ids.update(
                values[values.ne("")].tolist()
            )

    # Save core reports.
    pd.DataFrame(file_profiles).to_csv(
        OUTPUT_DIR / "file_profile.csv",
        index=False,
    )

    pd.DataFrame(missing_records).to_csv(
        OUTPUT_DIR / "missing_values.csv",
        index=False,
    )

    pd.DataFrame(column_records).to_csv(
        OUTPUT_DIR / "column_profiles.csv",
        index=False,
    )

    pd.DataFrame(duplicate_records).to_csv(
        OUTPUT_DIR / "duplicate_checks.csv",
        index=False,
    )

    pd.DataFrame(date_records).to_csv(
        OUTPUT_DIR / "date_quality.csv",
        index=False,
    )

    pd.DataFrame(coordinate_records).to_csv(
        OUTPUT_DIR / "coordinate_quality.csv",
        index=False,
    )

    # These are cross-year identifier sets. The result is useful
    # for an initial linkage check, but it assumes the collision
    # identifiers are comparable across the three annual extracts.
    # We will review that assumption against Phase B documentation.
    linkage_records = [
        {
            "check_name": "casualty_collision_id_not_found_in_collisions",
            "count": len(
                casualty_collision_ids - collision_ids_by_year
            ),
            "interpretation": (
                "Casualty collision IDs absent from all loaded "
                "collision extracts. Review before treating as orphans."
            ),
        },
        {
            "check_name": "collision_ids_without_any_casualty",
            "count": len(
                collision_ids_by_year - casualty_collision_ids
            ),
            "interpretation": (
                "Collision IDs not represented in the casualty extracts. "
                "This is not automatically an error."
            ),
        },
    ]

    pd.DataFrame(linkage_records).to_csv(
        OUTPUT_DIR / "linkage_quality.csv",
        index=False,
    )

    hash_records = [
        {
            "file_name": path.name,
            "sha256": sha256_file(path),
            "file_size_bytes": path.stat().st_size,
        }
        for path in files
    ]

    pd.DataFrame(hash_records).to_csv(
        OUTPUT_DIR / "reproducibility_hashes.csv",
        index=False,
    )

    print("\n" + "=" * 70)
    print("PHASE C QUALITY PROFILING COMPLETE")
    print("=" * 70)
    print(f"Files profiled: {len(files)}")
    print(f"Reports saved to: {OUTPUT_DIR}")

    for path in sorted(OUTPUT_DIR.glob("*.csv")):
        print(f"  - {path.name}")


if __name__ == "__main__":
    main()