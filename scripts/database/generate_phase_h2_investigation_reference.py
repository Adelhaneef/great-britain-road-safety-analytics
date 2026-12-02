
"""
Phase H2.6 - Generate the investigation interpretation reference.

Source:
    docs/phase_h2_investigation_interpretations.csv

Output:
    sql/phase_h2_investigation_reference.sql

The script validates the reference data and generates MySQL SQL.
It does not modify the database.
"""

import csv
from pathlib import Path
from hashlib import sha256


ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = ROOT / "docs/phase_h2_investigation_interpretations.csv"

SQL_PATH = ROOT / "sql/phase_h2_investigation_reference.sql"

FIELDS = [
    "candidate_id",
    "road_type",
    "speed_limit",
    "light_conditions",
    "evidence_summary",
    "investigation_hypothesis",
    "follow_up_evidence",
    "data_quality_notes"
]

# Previously validated Phase F identities.
# These are validation controls, not a new screening algorithm.

EXPECTED = {
    "F-01": (6, 30, 1),
    "F-02": (6, 60, 1),
    "F-03": (6, 30, 4),
    "F-04": (6, 20, 1),
    "F-05": (6, 60, 6),
    "F-06": (6, 40, 1),
    "F-07": (3, 70, 1),
    "F-08": (6, 20, 4),
    "F-09": (6, 50, 1),
    "F-10": (3, 30, 1)
}


def require(condition, message):

    if not condition:
        raise ValueError(message)


def sql_string(value):

    require(
        "\\" not in value
        and not any(ord(char) < 32 for char in value),
        "Unsupported character in reference text."
    )

    return "'" + value.replace("'", "''") + "'"


def main():

    with CSV_PATH.open(
        encoding="utf-8-sig",
        newline=""
    ) as source:

        reader = csv.DictReader(source)

        require(
            reader.fieldnames == FIELDS,
            "Unexpected CSV column structure."
        )

        rows = list(reader)

    require(
        len(rows) == 10,
        "Expected exactly 10 interpretation records."
    )

    observed = {}
    sql_rows = []

    for row in rows:

        require(
            set(row) == set(FIELDS),
            "Malformed CSV record."
        )

        require(
            all(
                row[field] is not None
                and row[field].strip()
                for field in FIELDS
            ),
            "Missing interpretation field."
        )

        candidate = row["candidate_id"]

        require(
            candidate not in observed,
            f"Duplicate candidate: {candidate}"
        )

        codes = (
            int(row["road_type"]),
            int(row["speed_limit"]),
            int(row["light_conditions"])
        )

        observed[candidate] = codes

        for field in FIELDS[4:]:

            require(
                "pending" not in row[field].lower(),
                f"Outdated placeholder: {candidate}, {field}"
            )

            require(
                len(row[field].encode("utf-8")) <= 65535,
                f"Reference text too long: {candidate}"
            )

        values = [
            sql_string(candidate),
            str(codes[0]),
            str(codes[1]),
            str(codes[2])
        ]

        values.extend(
            sql_string(row[field])
            for field in FIELDS[4:]
        )

        sql_rows.append(
            (candidate, "(" + ", ".join(values) + ")")
        )

    require(
        observed == EXPECTED,
        "Candidate identity or configuration mismatch."
    )

    require(
        len(set(observed.values())) == 10,
        "Duplicate candidate configuration."
    )

    source_hash = sha256(
        CSV_PATH.read_bytes()
    ).hexdigest()

    header = f"""-- Phase H2.6: Investigation interpretation reference
-- Generated from docs/phase_h2_investigation_interpretations.csv
-- Source SHA-256: {source_hash}
-- Original interpretation evidence: docs/phase_f_finding_cards/
-- Candidate identities validated against Phase F.

USE road_analysis;

CREATE TABLE ref_pbi_investigation (
    candidate_id VARCHAR(4) NOT NULL,
    road_type INT NOT NULL,
    speed_limit INT NOT NULL,
    light_conditions INT NOT NULL,

    evidence_summary TEXT NOT NULL,
    investigation_hypothesis TEXT NOT NULL,
    follow_up_evidence TEXT NOT NULL,
    data_quality_notes TEXT NOT NULL,

    PRIMARY KEY (candidate_id),

    UNIQUE KEY uq_pbi_investigation_configuration (
        road_type,
        speed_limit,
        light_conditions
    )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;

START TRANSACTION;

INSERT INTO ref_pbi_investigation (
    candidate_id,
    road_type,
    speed_limit,
    light_conditions,
    evidence_summary,
    investigation_hypothesis,
    follow_up_evidence,
    data_quality_notes
) VALUES
"""

    sql = (
        header
        + ",\n".join(
            value
            for _, value in sorted(sql_rows)
        )
        + ";\n\nCOMMIT;\n"
    )

    if SQL_PATH.exists():

        require(
            SQL_PATH.read_text(encoding="utf-8") == sql,
            "Existing SQL differs. Inspect before replacing."
        )

        print("Existing generated SQL is identical.")

    else:

        with SQL_PATH.open(
            mode="x",
            encoding="utf-8",
            newline="\n"
        ) as output:

            output.write(sql)

    print("\n========== REFERENCE VALIDATION ==========")
    print("Interpretation records:", len(rows))
    print("Unique candidate IDs:", len(observed))
    print("Unique configurations:", len(set(observed.values())))
    print("Candidate identity mismatches: 0")
    print("Missing interpretation fields: 0")
    print("Outdated placeholders: 0")
    print("Source SHA-256:", source_hash)
    print("Generated SQL:", SQL_PATH)
    print("\nINVESTIGATION REFERENCE GENERATION: PASS")
    print("No database changes have been made.")


if __name__ == "__main__":
    main()
