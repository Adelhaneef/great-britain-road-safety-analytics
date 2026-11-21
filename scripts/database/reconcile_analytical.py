
import sys

import mysql.connector

from load_staging import get_database_config
from generate_analytical_sql import (
    get_columns,
    conversion_expression,
)


TABLES = {
    "collisions": {
        "staging": "stg_collisions",
        "keys": ["collision_index"],
    },
    "casualties": {
        "staging": "stg_casualties",
        "keys": ["collision_index", "casualty_reference"],
    },
}


def reconcile_table(connection, table, config):
    staging = config["staging"]
    keys = config["keys"]

    cursor = connection.cursor()

    try:
        columns = get_columns(cursor, table)

        if not columns:
            raise ValueError(
                f"No analytical columns found for {table}"
            )

        # Match analytical rows to staging rows using
        # the actual primary-key columns.
        join_conditions = []

        for key in keys:
            if key == "casualty_reference":
                join_conditions.append(
                    "a.`casualty_reference` = "
                    "CAST(s.`casualty_reference` AS UNSIGNED)"
                )
            else:
                join_conditions.append(
                     f"a.`{key}` = s.`{key}`"
                )

        join_sql = " AND ".join(join_conditions)

        # Count records independently.
        cursor.execute(
            f"SELECT COUNT(*) FROM `{table}`"
        )
        analytical_count = cursor.fetchone()[0]

        cursor.execute(
            f"SELECT COUNT(*) FROM `{staging}`"
        )
        staging_count = cursor.fetchone()[0]

        # Check for analytical records without a staging match.
        cursor.execute(
            f"""
            SELECT COUNT(*)
            FROM `{table}` a
            LEFT JOIN `{staging}` s
                ON {join_sql}
            WHERE s.`collision_index` IS NULL
            """
        )

        unmatched_analytical = cursor.fetchone()[0]

        # Check for staging records without an analytical match.
        cursor.execute(
            f"""
            SELECT COUNT(*)
            FROM `{staging}` s
            LEFT JOIN `{table}` a
                ON {join_sql}
            WHERE a.`collision_index` IS NULL
            """
        )

        unmatched_staging = cursor.fetchone()[0]

        print(f"\n{table.upper()}")
        print("-" * 45)
        print(f"Staging rows: {staging_count:,}")
        print(f"Analytical rows: {analytical_count:,}")
        print(
            f"Unmatched staging rows: "
            f"{unmatched_staging:,}"
        )
        print(
            f"Unmatched analytical rows: "
            f"{unmatched_analytical:,}"
        )

        if staging_count != analytical_count:
            raise ValueError(
                f"Row-count mismatch in {table}"
            )

        if unmatched_staging or unmatched_analytical:
            raise ValueError(
                f"Unmatched records detected in {table}"
            )

        # Compare every analytical column against
        # its converted staging value.
        mismatch_columns = []

        for column in columns:
            name = column[0]

            expected_expression = conversion_expression(
                column,
                table_alias="s",
            )

            query = f"""
                SELECT COUNT(*)
                FROM `{table}` a
                INNER JOIN `{staging}` s
                    ON {join_sql}
                WHERE NOT (
                    a.`{name}` <=> {expected_expression}
                )
            """

            cursor.execute(query)
            mismatch_count = cursor.fetchone()[0]

            if mismatch_count:
                mismatch_columns.append(
                    (name, mismatch_count)
                )

            print(
                f"{name}: {mismatch_count:,} mismatches"
            )

        if mismatch_columns:
            print("\nCOLUMN RECONCILIATION FAILED")

            for name, count in mismatch_columns:
                print(f"{name}: {count:,} mismatches")

            return False

        print(
            f"\nAll {len(columns)} analytical "
            "columns reconciled successfully."
        )

        return True

    finally:
        cursor.close()


def main():
    connection = None

    try:
        connection = mysql.connector.connect(
            **get_database_config()
        )

        # Reconciliation must not modify the database.
        connection.autocommit = False

        all_passed = True

        for table, config in TABLES.items():
            passed = reconcile_table(
                connection,
                table,
                config,
            )

            if not passed:
                all_passed = False

        connection.rollback()

        if not all_passed:
            print("\nANALYTICAL RECONCILIATION FAILED")
            sys.exit(1)

        print("\nALL ANALYTICAL RECONCILIATIONS PASSED")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("\nRECONCILIATION ERROR")
        print(error)

        sys.exit(1)

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
