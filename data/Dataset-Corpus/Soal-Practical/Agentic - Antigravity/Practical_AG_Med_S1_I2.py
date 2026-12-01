#!/usr/bin/env python3
"""
csv_to_sqlite.py — Import a CSV file into a SQLite database.

Usage:
    python csv_to_sqlite.py <csv_file>

The script creates a SQLite database named after the CSV file
(e.g. data.csv → data.db) and loads every row into a 'records' table.
"""

import csv
import sqlite3
import sys
from pathlib import Path


def sanitize_column(name: str) -> str:
    """
    Wrap a column name in double-quotes so SQLite handles spaces,
    reserved words, and special characters safely.
    """
    # Strip surrounding whitespace, then escape any embedded double-quotes
    return '"' + name.strip().replace('"', '""') + '"'


def infer_db_path(csv_path: Path) -> Path:
    """Derive the .db filename from the CSV filename (same directory)."""
    return csv_path.with_suffix(".db")


def create_table(cursor: sqlite3.Cursor, columns: list[str]) -> None:
    """Drop and re-create the 'records' table to match the CSV headers."""
    col_defs = ", ".join(sanitize_column(col) + " TEXT" for col in columns)
    cursor.execute("DROP TABLE IF EXISTS records")
    cursor.execute("CREATE TABLE records (" + col_defs + ")")


def build_insert(columns: list[str]) -> str:
    """
    Build an INSERT statement using string concatenation.
    Values are supplied as '?' placeholders to let sqlite3 handle escaping.
    """
    col_list = ", ".join(sanitize_column(col) for col in columns)
    placeholders = ", ".join("?" for _ in columns)
    return "INSERT INTO records (" + col_list + ") VALUES (" + placeholders + ")"


def import_csv(csv_path: Path) -> int:
    """
    Read *csv_path*, create a matching SQLite database, insert every row,
    and return the number of rows imported.
    """
    db_path = infer_db_path(csv_path)

    with open(csv_path, newline="", encoding="utf-8") as fh:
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
                values = [row.get(col, "") for col in columns]
                cursor.execute(insert_sql, values)
                row_count += 1

            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    print(f"Database : {db_path}")
    print(f"Table    : records  ({len(columns)} columns)")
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
        print(f"Warning: '{csv_path.name}' does not have a .csv extension, proceeding anyway.")

    try:
        import_csv(csv_path)
    except Exception as exc:
        print(f"Import failed: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
