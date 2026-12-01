import sqlite3
import sys


DATABASE_FILE = "database.db"


def split_sql_statements(sql_text):
    """Split SQL text into statements using semicolons."""
    return [statement.strip() for statement in sql_text.split(";") if statement.strip()]


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <migration.sql>")
        sys.exit(1)

    migration_file = sys.argv[1]

    try:
        with open(migration_file, "r", encoding="utf-8") as file:
            sql_text = file.read()
    except OSError as error:
        print(f"Failure: Could not read migration file: {error}")
        sys.exit(1)

    statements = split_sql_statements(sql_text)

    if not statements:
        print("Failure: No SQL statements found in the migration file.")
        sys.exit(1)

    connection = sqlite3.connect(DATABASE_FILE)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS migrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                migration_file TEXT NOT NULL,
                executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

        print(f"Applying migration: {migration_file}")
        print(f"Found {len(statements)} SQL statement(s).")

        for index, statement in enumerate(statements, start=1):
            try:
                cursor.execute(statement)

                cursor.execute(
                    """
                    INSERT INTO migrations (migration_file)
                    VALUES (?)
                    """,
                    (migration_file,)
                )

                print(f"Statement {index}: SUCCESS")

            except sqlite3.Error as error:
                print(f"Statement {index}: FAILURE")
                print(f"Failed statement:")
                print(statement)
                print(f"Error: {error}")

                print("Rolling back all changes...")
                connection.rollback()
                print("Migration FAILED. All changes have been rolled back.")
                sys.exit(1)

        connection.commit()
        print("Migration completed successfully.")

    except sqlite3.Error as error:
        connection.rollback()
        print(f"Migration FAILED: {error}")
        print("All changes have been rolled back.")
        sys.exit(1)

    finally:
        connection.close()


if __name__ == "__main__":
    main()