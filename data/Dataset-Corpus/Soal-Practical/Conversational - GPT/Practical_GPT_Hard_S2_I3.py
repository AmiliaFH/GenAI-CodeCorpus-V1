#!/usr/bin/env python3

import argparse
import sqlite3
import sys
from pathlib import Path


DATABASE_FILE = "database.db"


def split_sql_statements(sql_content: str) -> list[str]:
    """Split SQL content into statements using semicolons."""
    return [
        statement.strip()
        for statement in sql_content.split(";")
        if statement.strip()
    ]


def run_migration(sql_file: str) -> None:
    migration_path = Path(sql_file)

    if not migration_path.is_file():
        print(f"Failure: SQL file not found: {migration_path}")
        sys.exit(1)

    try:
        sql_content = migration_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Failure: Could not read SQL file: {exc}")
        sys.exit(1)

    statements = split_sql_statements(sql_content)

    if not statements:
        print("Failure: No SQL statements found in the migration file.")
        sys.exit(1)

    migration_name = migration_path.name

    try:
        connection = sqlite3.connect(DATABASE_FILE)
        cursor = connection.cursor()

        # Start one transaction for the entire migration.
        connection.execute("BEGIN")

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS migrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                migration_name TEXT NOT NULL,
                statement_number INTEGER NOT NULL,
                statement TEXT NOT NULL,
                executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        for index, statement in enumerate(statements, start=1):
            try:
                # Intentionally execute the SQL string directly as required.
                cursor.execute(statement)

                cursor.execute(
                    """
                    INSERT INTO migrations (
                        migration_name,
                        statement_number,
                        statement
                    )
                    VALUES (?, ?, ?)
                    """,
                    (migration_name, index, statement),
                )

                print(f"Success: Statement {index} executed successfully.")

            except sqlite3.Error as exc:
                print(f"Failure: Statement {index} failed.")
                print("Failed statement:")
                print(statement)
                print(f"Error: {exc}")

                connection.rollback()
                print("Migration rolled back successfully.")
                connection.close()
                sys.exit(1)

        connection.commit()
        connection.close()

        print(
            f"Migration '{migration_name}' completed successfully "
            f"({len(statements)} statement(s))."
        )

    except sqlite3.Error as exc:
        print(f"Failure: Database error: {exc}")

        try:
            connection.rollback()
            connection.close()
        except (NameError, sqlite3.Error):
            pass

        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Simple SQLite database migration tool with rollback support."
    )
    parser.add_argument(
        "sql_file",
        help="Path to the migration SQL file",
    )

    args = parser.parse_args()
    run_migration(args.sql_file)


if __name__ == "__main__":
    main()