
import re
import sys
from decimal import Decimal, InvalidOperation

import mysql.connector

from load_staging import get_database_config


TABLES = {
    "collisions": "stg_collisions",
    "casualties": "stg_casualties",
}

BATCH_SIZE = 5000

INTEGER_TYPES = {
    "tinyint": 8,
    "smallint": 16,
    "mediumint": 24,
    "int": 32,
    "bigint": 64,
}

NUMERIC_TYPES = set(INTEGER_TYPES) | {
    "decimal", "double", "float"
}

INTEGER_PATTERN = re.compile(r"^[+-]?\d+$")

DECIMAL_PATTERN = re.compile(
    r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)"
    r"(?:[eE][+-]?\d+)?$"
)


def get_numeric_columns(cursor, table):
    cursor.execute(
        """
        SELECT COLUMN_NAME, DATA_TYPE,
               COLUMN_TYPE, IS_NULLABLE,
               NUMERIC_PRECISION, NUMERIC_SCALE
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = %s
          AND DATA_TYPE IN (
              'tinyint', 'smallint', 'mediumint',
              'int', 'bigint', 'decimal',
              'double', 'float'
          )
        ORDER BY ORDINAL_POSITION
        """,
        (table,),
    )
    return cursor.fetchall()


def validate_value(value, column):
    name, data_type, column_type, nullable, precision, scale = column

    if value is None or value == "":
        if nullable == "YES":
            return None
        return "Required numeric value is missing"

    if data_type in INTEGER_TYPES:
        if not INTEGER_PATTERN.fullmatch(value):
            return "Invalid integer format"

        number = int(value)
        bits = INTEGER_TYPES[data_type]
        unsigned = "unsigned" in column_type.lower()

        minimum = 0 if unsigned else -(2 ** (bits - 1))
        maximum = (
            (2 ** bits) - 1
            if unsigned
            else (2 ** (bits - 1)) - 1
        )

        if not minimum <= number <= maximum:
            return "Integer outside MySQL type range"

        return None

    if not DECIMAL_PATTERN.fullmatch(value):
        return "Invalid numeric format"

    try:
        number = Decimal(value)
    except InvalidOperation:
        return "Cannot parse numeric value"

    if not number.is_finite():
        return "Non-finite numeric value"

    if data_type == "decimal":
        scale = int(scale)
        precision = int(precision)

        maximum = Decimal(10) ** (precision - scale)

        if abs(number) >= maximum:
            return "Decimal outside MySQL type range"

        # The destination has a fixed number of decimal places.
        # Check whether rounding would exceed half a unit.
        quantum = Decimal(1).scaleb(-scale)
        rounded = number.quantize(quantum)

        if abs(number - rounded) > quantum / 2:
            return "Unexpected decimal precision loss"

    elif data_type in {"double", "float"}:
        try:
            converted = float(value)
        except (ValueError, OverflowError):
            return "Cannot convert to floating point"

        if converted == float("inf") or converted == float("-inf"):
            return "Floating-point overflow"

    return None


def validate_table(connection, table, staging_table):
    metadata_cursor = connection.cursor()

    try:
        columns = get_numeric_columns(metadata_cursor, table)
    finally:
        metadata_cursor.close()

    if not columns:
        raise ValueError(
            f"No numeric columns found for {table}"
        )

    names = [column[0] for column in columns]

    quoted_columns = ", ".join(
        f"`{name}`" for name in names
    )

    cursor = connection.cursor()

    errors = []
    error_count = 0
    checked = 0

    try:
        cursor.execute(
            f"SELECT {quoted_columns} FROM `{staging_table}`"
        )

        while True:
            rows = cursor.fetchmany(BATCH_SIZE)

            if not rows:
                break

            for row in rows:
                checked += 1

                for value, column in zip(row, columns):
                    issue = validate_value(value, column)

                    if issue:
                        error_count += 1

                        if len(errors) < 20:
                            errors.append(
                                (
                                    checked,
                                    column[0],
                                    value,
                                    issue,
                                )
                            )

            print(
                f"{table}: {checked:,} rows checked",
                end="\r",
            )

    finally:
        cursor.close()

    print(f"{table}: {checked:,} rows checked")

    if error_count > 0:
        print(f"\nVALIDATION FAILED: {table}")
        print(f"Total invalid values: {error_count:,}")

        for row_number, name, value, issue in errors:
            print(
                f"Row {row_number}, {name}: "
                f"{value!r} — {issue}"
            )

        return False

    print(f"Numeric validation passed: {table}")
    return True


def main():
    connection = None

    try:
        connection = mysql.connector.connect(
            **get_database_config()
        )

        all_passed = True

        for table, staging_table in TABLES.items():
            passed = validate_table(
                connection,
                table,
                staging_table,
            )

            if not passed:
                all_passed = False

        if not all_passed:
            print("\nNUMERIC VALIDATION FAILED")
            sys.exit(1)

        print("\nALL NUMERIC VALIDATIONS PASSED")

    except Exception as error:
        print("\nVALIDATION ERROR")
        print(error)
        sys.exit(1)

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
