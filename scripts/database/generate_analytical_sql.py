
from pathlib import Path

import mysql.connector

from load_staging import get_database_config


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_FILE = (
    PROJECT_ROOT / "sql" / "phase_d_load_analytical.sql"
)

TABLES = ["collisions", "casualties"]


def get_columns(cursor, table_name):
    cursor.execute(
        """
        SELECT COLUMN_NAME, DATA_TYPE, COLUMN_TYPE,
               IS_NULLABLE
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = %s
        ORDER BY ORDINAL_POSITION
        """,
        (table_name,),
    )

    return cursor.fetchall()




def conversion_expression(column, table_alias=None):
    name, data_type, column_type, nullable = column

    quoted_name = (
        f"{table_alias}.`{name}`"
        if table_alias
        else f"`{name}`"
    )

    # Convert dates from DD/MM/YYYY to MySQL DATE.
    if data_type == "date":
        return (
            f"STR_TO_DATE(NULLIF({quoted_name}, ''), "
            f"'%d/%m/%Y')"
        )

    # Convert time strings into MySQL TIME.
    if data_type == "time":
        return (
            f"CASE WHEN {quoted_name} IS NULL "
            f"OR {quoted_name} = '' THEN NULL "
            f"ELSE CAST({quoted_name} AS TIME) END"
        )

    # Convert empty strings to NULL for nullable columns.
    source = (
        f"NULLIF({quoted_name}, '')"
        if nullable == "YES"
        else quoted_name
    )

    integer_types = {
        "tinyint",
        "smallint",
        "mediumint",
        "int",
        "bigint",
    }

    # Integer columns.
    if data_type in integer_types:
        if "unsigned" in column_type.lower():
            return f"CAST({source} AS UNSIGNED)"

        return f"CAST({source} AS SIGNED)"

    # Decimal columns, including coordinates.
    # DOUBLE first supports scientific notation.
    if data_type == "decimal":
        precision = column_type.upper()

        return (
            f"CAST(CAST({source} AS DOUBLE) "
            f"AS {precision})"
        )

    # Floating-point columns.
    if data_type in {"double", "float"}:
        return f"CAST({source} AS DOUBLE)"

    # Text columns.
    if nullable == "YES":
        return f"NULLIF({quoted_name}, '')"

    return quoted_name

def generate_insert(cursor, table_name):
    staging_table = f"stg_{table_name}"

    columns = get_columns(cursor, table_name)
    staging_columns = {
        row[0] for row in get_columns(cursor, staging_table)
    }

    if not columns:
        raise ValueError(
            f"No columns found for {table_name}"
        )

    missing = [
        col[0] for col in columns
        if col[0] not in staging_columns
    ]

    if missing:
        raise ValueError(
            f"Missing staging columns: {missing}"
        )

    target_columns = ",\n    ".join(
        f"`{col[0]}`" for col in columns
    )

    expressions = ",\n    ".join(
        conversion_expression(col)
        for col in columns
    )

    return (
        f"INSERT INTO `{table_name}` (\n"
        f"    {target_columns}\n"
        f")\n"
        f"SELECT\n"
        f"    {expressions}\n"
        f"FROM `{staging_table}`;"
    )


def main():
    connection = None

    try:
        connection = mysql.connector.connect(
            **get_database_config()
        )

        cursor = connection.cursor()

        statements = [
            generate_insert(cursor, table)
            for table in TABLES
        ]

        cursor.close()

        header = (
            "-- Phase D analytical loading SQL\n"
            "-- Generated from verified MySQL schema.\n"
            "-- Execute only through the validated Python loader.\n"
            "-- Do not run directly before preflight checks.\n\n"
        )

        OUTPUT_FILE.write_text(
            header + "\n\n".join(statements) + "\n",
            encoding="utf-8",
        )

        print("Generated:", OUTPUT_FILE)
        print("Statements:", len(statements))

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
