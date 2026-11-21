
import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

# Load credentials from the project-root .env file
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

config = {
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
}

# Check that required configuration exists
required = ["host", "database", "user", "password"]
missing = [key for key in required if not config.get(key)]

if missing:
    raise ValueError(f"Missing database configuration: {missing}")

connection = None

try:
    connection = mysql.connector.connect(**config)

    cursor = connection.cursor()
    cursor.execute(
        "SELECT DATABASE(), VERSION(), CURRENT_USER()"
    )

    result = cursor.fetchone()

    print("Connection successful!")
    print("Database:", result[0])
    print("MySQL version:", result[1])
    print("Authenticated account:", result[2])

    cursor.close()

except mysql.connector.Error as error:
    print("MySQL connection failed:", error)

finally:
    if connection and connection.is_connected():
        connection.close()
        print("Connection closed.")
