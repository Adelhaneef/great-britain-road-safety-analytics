import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text


# Locate the project root independently of the current directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

required_settings = [
    "DB_HOST",
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
]

missing = [
    key for key in required_settings
    if not os.getenv(key)
]

if missing:
    print(f"FAIL: Missing .env settings: {', '.join(missing)}")
    sys.exit(1)


try:
    # Build the connection URL safely, including special characters
    # in the username or password.
    url = URL.create(
        drivername="mysql+pymysql",
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        database=os.environ["DB_NAME"],
    )

    engine = create_engine(url, pool_pre_ping=True)

    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT VERSION()")
        ).scalar_one()

        print(f"Connected to MySQL version: {version}")

        # Check the major server version.
        version_parts = version.split("-")[0].split(".")
        major = int(version_parts[0])
        minor = int(version_parts[1])

        if (major, minor) < (8, 0):
            raise RuntimeError(
                f"MySQL 8.0+ is required; found {version}"
            )

        print("PASS: MySQL 8.0+ version check")

        # Test a Common Table Expression and ROW_NUMBER().
        result = connection.execute(
            text("""
                WITH test_data AS (
                    SELECT 10 AS value
                    UNION ALL
                    SELECT 20 AS value
                )
                SELECT
                    value,
                    ROW_NUMBER() OVER (
                        ORDER BY value
                    ) AS row_num
                FROM test_data
                ORDER BY value
            """)
        ).all()

        expected = [(10, 1), (20, 2)]
        actual = [tuple(row) for row in result]

        if actual != expected:
            raise RuntimeError(
                f"Unexpected SQL test result: {actual}"
            )

        print("PASS: CTE test")
        print("PASS: Window-function test")

    engine.dispose()
    print("ALL GOOD")

except Exception as error:
    print(f"FAIL: {type(error).__name__}: {error}")
    sys.exit(1)