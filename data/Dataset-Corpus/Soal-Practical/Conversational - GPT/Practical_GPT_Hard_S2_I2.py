import sqlite3
import sys
from pathlib import Path


DATABASE_FILE = "database.db"


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <migration.sql>")
        sys.exit(1)

    migration_path = Path(sys.argv[1])

    if not migration_path.is_file():
        print(f"Failure: Migration file not found: {migration_path}")
        sys.exit(1)

    try:
        sql_content = migration_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Failure: Could not read migration file: {exc}")
        sys.exit(1)

    # Split SQL statements using semicolons.
    statements = [
        statement.strip()
        for statement in sql_content.split(";")
        if statement.strip()
    ]

    if not statements:
        print("Failure: No SQL statements found in migration file.")
        sys.exit(1)

    connection = None

    try:
        connection = sqlite3.connect(DATABASE_FILE)

        # Create the migration tracking table outside the migration transaction.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS migrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                migration_name TEXT NOT NULL UNIQUE,
                executed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()

        migration_name = migration_path.name

        existing = connection.execute(
            "SELECT 1 FROM migrations WHERE migration_name = ?",
            (migration_name,),
        ).fetchone()

        if existing:
            print(f"Failure: Migration '{migration_name}' has already been executed.")
            sys.exit(1)

        connection.execute("BEGIN")

        for index, statement in enumerate(statements, start=1):
            try:
                # Execute the SQL statement directly as required.
                connection.execute(statement)
                print(f"Success: Statement {index} executed successfully.")
            except sqlite3.Error as exc:
                print(f"Failure: Statement {index} failed.")
                print(f"Failed statement:\n{statement}")
                print(f"Error: {exc}")

                connection.rollback()
                print("Failure: All changes have been rolled back.")
                sys.exit(1)

        connection.execute(
            "INSERT INTO migrations (migration_name) VALUES (?)",
            (migration_name,),
        )

        connection.commit()
        print(f"Success: Migration '{migration_name}' completed successfully.")

    except sqlite3.Error as exc:
        if connection is not None:
            connection.rollback()

        print(f"Failure: Database operation failed: {exc}")
        print("Failure: All changes have been rolled back.")
        sys.exit(1)

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()