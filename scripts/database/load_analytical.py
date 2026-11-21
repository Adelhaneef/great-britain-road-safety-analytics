
import argparse
import sys
from pathlib import Path

import mysql.connector

from load_staging import get_database_config
from generate_analytical_sql import generate_insert
from validate_analytical_inputs import validate_table


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SQL_FILE = (
    PROJECT_ROOT / "sql" / "phase_d_load_analytical.sql"
)

EXPECTED_TABLES = (
    ("collisions", "stg_collisions"),
    ("casualties", "stg_casualties"),
)


def get_count(cursor, table):
    cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
    return cursor.fetchone()[0]


def read_sql_statements():
    if not SQL_FILE.is_file():
        raise FileNotFoundError(
            f"SQL file not found: {SQL_FILE}"
        )

    content = SQL_FILE.read_text(encoding="utf-8")

    statements = [
        statement.strip()
        for statement in content.split(";")
        if statement.strip()
    ]

    # Remove leading SQL comments from each statement.
    cleaned = []

    for statement in statements:
        lines = [
            line for line in statement.splitlines()
            if not line.strip().startswith("--")
        ]
        sql = "\n".join(lines).strip()

        if sql:
            cleaned.append(sql)

    if len(cleaned) != 2:
        raise ValueError(
            "Expected exactly two analytical INSERT statements."
        )

    for (table, staging), sql in zip(
        EXPECTED_TABLES, cleaned
    ):
        expected_start = f"INSERT INTO `{table}`"

        if not sql.startswith(expected_start):
            raise ValueError(
                f"Unexpected SQL statement for {table}"
            )

        expected_source = f"FROM `{staging}`"

        if expected_source not in sql:
            raise ValueError(
                f"Missing expected source: {staging}"
            )

    return cleaned

def verify_generated_sql(connection, statements):
    cursor = connection.cursor()

    try:
        expected = [
            generate_insert(cursor, table).rstrip(";")
            for table, _ in EXPECTED_TABLES
        ]

        for table_index, (actual, generated) in enumerate(
            zip(statements, expected),
            start=1,
        ):
            if actual != generated:
                raise ValueError(
                    f"SQL statement {table_index} does not match "
                    "the current database schema. "
                    "Regenerate and review the SQL file."
                )

        print("Generated SQL verification passed.")

    finally:
        cursor.close()

def validate_staging(connection):
    print("\nRunning numeric preflight validation...")

    for table, staging in EXPECTED_TABLES:
        if not validate_table(connection, table, staging):
            raise ValueError(
                f"Numeric validation failed: {staging}"
            )


def validate_counts(cursor, expected_counts):
    for table, expected in expected_counts.items():
        actual = get_count(cursor, table)

        print(
            f"{table}: expected {expected:,}, "
            f"actual {actual:,}"
        )

        if actual != expected:
            raise ValueError(
                f"Row-count mismatch in {table}"
            )


def validate_relationships(cursor):
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM casualties ca
        LEFT JOIN collisions co
          ON ca.collision_index = co.collision_index
        WHERE co.collision_index IS NULL
        """
    )

    orphan_count = cursor.fetchone()[0]

    print("Orphan casualties:", orphan_count)

    if orphan_count != 0:
        raise ValueError(
            "Casualties contain invalid collision references."
        )


def main():
    parser = argparse.ArgumentParser(
        description="Load MySQL analytical tables safely."
    )

    parser.add_argument(
        "--execute",
        action="store_true",
        help="Explicitly permit analytical inserts.",
    )

    args = parser.parse_args()

    connection = None

    try:
        statements = read_sql_statements()

        connection = mysql.connector.connect(
            **get_database_config()
        )

        connection.autocommit = False
        verify_generated_sql(connection, statements)
        cursor = connection.cursor()

        try:
            # Refuse to overwrite existing analytical records.
            for table, _ in EXPECTED_TABLES:
                existing = get_count(cursor, table)

                if existing != 0:
                    raise ValueError(
                        f"{table} already contains "
                        f"{existing:,} records."
                    )

            expected_counts = {}

            for table, staging in EXPECTED_TABLES:
                expected_counts[table] = get_count(
                    cursor, staging
                )

            print("Expected row counts:", expected_counts)

            # Validate staging values before inserting.
            validate_staging(connection)

            if not args.execute:
                print(
                    "\nPREFLIGHT PASSED. "
                    "No analytical records inserted."
                )
                print(
                    "Use --execute to perform the load."
                )
                return

            # End the read-only preflight transaction.
            # No database changes have been made.
            connection.rollback()

            # Start a fresh transaction for both analytical inserts.
            print("\nBeginning analytical transaction...")

            connection.start_transaction()

            for (table, _), sql in zip(
                EXPECTED_TABLES, statements
            ):
                print(f"Inserting {table}...")
                cursor.execute(sql)

            print("\nValidating inserted records...")

            validate_counts(cursor, expected_counts)
            validate_relationships(cursor)

            connection.commit()

            print("\nANALYTICAL LOAD COMMITTED")
            print("Both analytical tables loaded successfully.")

        finally:
            cursor.close()

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("\nANALYTICAL LOAD FAILED")
        print(error)
        print("Uncommitted analytical inserts rolled back.")

        sys.exit(1)

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
