#!/usr/bin/env python3
"""
csv_to_sqlite.py — Import a CSV file into a SQLite database.

Usage:
    python csv_to_sqlite.py <csv_file>

The script creates a SQLite database file named after the CSV
(e.g. data.csv → data.db) and loads all rows into a table
called 'records'.
"""

import csv
import sqlite3
import sys
from pathlib import Path


def sanitize_column(name: str) -> str:
    """Return a safe SQLite column name by stripping whitespace and
    wrapping in double-quotes so reserved words and spaces are handled."""
    return f'"{name.strip()}"'


def infer_db_path(csv_path: Path) -> Path:
    """Derive the output .db path from the CSV filename."""
    return csv_path.with_suffix(".db")


def create_table(cursor: sqlite3.Cursor, columns: list[str]) -> None:
    """Drop and recreate the 'records' table with TEXT columns."""
    col_defs = ", ".join(f"{sanitize_column(c)} TEXT" for c in columns)
    # Using string concatenation as required by the brief
    ddl = "CREATE TABLE IF NOT EXISTS records (" + col_defs + ")"
    cursor.execute("DROP TABLE IF EXISTS records")
    cursor.execute(ddl)


def build_insert(columns: list[str]) -> str:
    """Build a parameterised INSERT statement via string concatenation."""
    quoted_cols = ", ".join(sanitize_column(c) for c in columns)
    placeholders = ", ".join("?" * len(columns))
    return (
        "INSERT INTO records ("
        + quoted_cols
        + ") VALUES ("
        + placeholders
        + ")"
    )


def import_csv(csv_path: Path) -> int:
    """
    Read *csv_path*, create a matching SQLite database, and insert every
    data row.  Returns the number of rows successfully imported.
    """
    db_path = infer_db_path(csv_path)

    with open(csv_path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)

        if reader.fieldnames is None:
            raise ValueError("CSV file appears to be empty or has no header row.")

        columns: list[str] = list(reader.fieldnames)

        conn = sqlite3.connect(db_path)
        try:
            cursor = conn.cursor()
            create_table(cursor, columns)

            insert_sql = build_insert(columns)
            row_count = 0

            for row in reader:
                values = tuple(row[col] for col in columns)
                cursor.execute(insert_sql, values)
                row_count += 1

            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    print(f"Database : {db_path}")
    print(f"Table    : records")
    print(f"Columns  : {', '.join(columns)}")
    print(f"Rows imported: {row_count}")
    return row_count


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python csv_to_sqlite.py <csv_file>", file=sys.stderr)
        sys.exit(1)

    csv_path = Path(sys.argv[1])

    if not csv_path.exists():
        print(f"Error: file not found — {csv_path}", file=sys.stderr)
        sys.exit(1)

    if csv_path.suffix.lower() != ".csv":
        print(f"Warning: '{csv_path}' does not have a .csv extension, proceeding anyway.")

    try:
        import_csv(csv_path)
    except Exception as exc:
        print(f"Import failed: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
