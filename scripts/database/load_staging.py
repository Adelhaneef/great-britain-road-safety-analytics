
import argparse
import os
import sys
from pathlib import Path

import pandas as pd
import mysql.connector
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BATCH_SIZE = 5000

DATASETS = [
    ("collisions", "stg_collisions"),
    ("casualties", "stg_casualties"),
]


def get_database_config():
    load_dotenv(PROJECT_ROOT / ".env")

    required = ["DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing = [key for key in required if not os.getenv(key)]

    if missing:
        raise ValueError(
            f"Missing database settings in .env: {missing}"
        )

    return {
        "host": os.getenv("DB_HOST"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "database": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
    }


def validate_input_file(entity, staging_table, cursor):
    file_path = (
        PROJECT_ROOT / "data" / "processed"
        / f"{entity}_clean.csv"
    )

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    csv_columns = list(
        pd.read_csv(file_path, nrows=0).columns
    )

    if len(csv_columns) != len(set(csv_columns)):
        raise ValueError(f"Duplicate CSV headers in {file_path}")

    cursor.execute(f"SHOW COLUMNS FROM `{staging_table}`")
    database_columns = [row[0] for row in cursor.fetchall()]

    if set(csv_columns) != set(database_columns):
        missing = set(csv_columns) - set(database_columns)
        extra = set(database_columns) - set(csv_columns)

        raise ValueError(
            f"Schema mismatch for {staging_table}. "
            f"Missing: {missing}; Extra: {extra}"
        )

    return file_path, csv_columns


def load_dataset(connection, entity, staging_table,
                 file_path, columns):

    column_sql = ", ".join(f"`{col}`" for col in columns)
    placeholders = ", ".join(["%s"] * len(columns))

    insert_sql = (
        f"INSERT INTO `{staging_table}` "
        f"({column_sql}) VALUES ({placeholders})"
    )

    total_inserted = 0

    for chunk in pd.read_csv(
        file_path,
        dtype=str,
        keep_default_na=False,
        chunksize=BATCH_SIZE,
        low_memory=False,
    ):
        rows = list(chunk.itertuples(index=False, name=None))

        cursor = connection.cursor()

        try:
            cursor.executemany(insert_sql, rows)
            connection.commit()
            total_inserted += len(rows)

        except Exception:
            connection.rollback()
            raise

        finally:
            cursor.close()

        print(
            f"{entity}: {total_inserted:,} rows inserted"
        )

    return total_inserted


def main():
    parser = argparse.ArgumentParser(
        description="Load processed CSVs into MySQL staging tables."
    )

    parser.add_argument(
        "--replace-staging",
        action="store_true",
        help="Clear both staging tables before loading."
    )

    args = parser.parse_args()

    if not args.replace_staging:
        parser.error(
            "Use --replace-staging to explicitly confirm "
            "that existing staging data may be cleared."
        )

    connection = None

    try:
        config = get_database_config()
        connection = mysql.connector.connect(**config)

        print("Connected to:", config["database"])

        cursor = connection.cursor()

        # Validate both files and database schemas before clearing.
        validated = []

        for entity, staging_table in DATASETS:
            file_path, columns = validate_input_file(
                entity, staging_table, cursor
            )

            validated.append(
                (entity, staging_table, file_path, columns)
            )

            print(
                f"Schema check passed: {entity} "
                f"({len(columns)} columns)"
            )

        cursor.close()

        # Explicit replacement of staging data.
        cursor = connection.cursor()

        cursor.execute("TRUNCATE TABLE stg_casualties")
        cursor.execute("TRUNCATE TABLE stg_collisions")

        cursor.close()

        print("\nExisting staging contents cleared.")
        print("Starting batch loading...\n")

        results = {}

        for entity, staging_table, file_path, columns in validated:
            inserted = load_dataset(
                connection,
                entity,
                staging_table,
                file_path,
                columns,
            )

            results[staging_table] = inserted

        print("\nSTAGING LOAD SUMMARY")
        print("--------------------")

        for table, count in results.items():
            print(f"{table}: {count:,} rows")

        print("\nStaging load completed.")

    
    except Exception as error:
        print("\nSTAGING LOAD FAILED")
        print(error)

        # Remove partial staging data after a failed load.
        if connection and connection.is_connected():
            cleanup_cursor = connection.cursor()

            try:
                cleanup_cursor.execute(
                    "TRUNCATE TABLE stg_casualties"
                )
                cleanup_cursor.execute(
                    "TRUNCATE TABLE stg_collisions"
                )
                print("Partial staging data cleared.")

            except mysql.connector.Error as cleanup_error:
                print("WARNING: Could not clear staging tables.")
                print(cleanup_error)

            finally:
                cleanup_cursor.close()

        sys.exit(1)


if __name__ == "__main__":
    main()
