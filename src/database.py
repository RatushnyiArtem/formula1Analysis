from pathlib import Path
import sqlite3

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "database" / "f1.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"

def get_connection():
    connection = sqlite3.connect(DB_PATH)

    connection.execute("PRAGMA foreign_keys = ON")

    return connection

def create_tables(connection):
    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    connection.executescript(schema)

    print("Database tables created.")

TABLES = [
    "drivers",
    "constructors",
    "circuits",
    "status",
    "races",
    "results",
    "qualifying"
]


def import_datasets(connection):
    with connection:
        for table in reversed(TABLES):
            connection.execute(f"DELETE FROM {table}")

        for table in TABLES:
            df = pd.read_csv(PROCESSED_DIR / f"{table}.csv")

            columns = ", ".join(df.columns)
            placeholders = ", ".join(["?"] * len(df.columns))

            query = f"""
                INSERT INTO {table} ({columns})
                VALUES ({placeholders})
            """

            rows = df.astype(object).where(df.notna(), None)

            connection.executemany(
                query,
                rows.itertuples(index=False, name=None)
            )

            print(f"Imported {table}: {len(df)} records")

def validate_database(connection):
    for table in TABLES:
        count = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(f"{table}: {count} records")

    errors = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if errors:
        raise ValueError(f"Foreign key errors: {errors}")

    print("Database validation successful.")

def main():
    connection = get_connection()

    try:
        create_tables(connection)
        import_datasets(connection)
        validate_database(connection)
    finally:
        connection.close()


if __name__ == "__main__":
    main()