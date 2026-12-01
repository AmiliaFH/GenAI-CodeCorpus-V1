#!/usr/bin/env python3.11
"""
csv_to_sqlite.py — Import a CSV file into a SQLite database.

Usage:
    python3.11 csv_to_sqlite.py <csv_filename>

The script will create a SQLite database named after the CSV file
(e.g. data.csv → data.db) and load all rows into a 'records' table.
"""

import csv
import sqlite3
import sys
from pathlib import Path


def csv_to_sqlite(csv_path: str) -> None:
    path = Path(csv_path)

    if not path.exists():
        print(f"Error: file not found — '{csv_path}'", file=sys.stderr)
        sys.exit(1)

    if path.suffix.lower() != ".csv":
        print(f"Warning: '{csv_path}' does not have a .csv extension — proceeding anyway.")

    db_path = path.with_suffix(".db")

    with open(path, newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            print("Error: CSV file is empty or has no header row.", file=sys.stderr)
            sys.exit(1)

        columns = [name.strip() for name in reader.fieldnames]

        if not columns:
            print("Error: No columns found in CSV header.", file=sys.stderr)
            sys.exit(1)

        # Build CREATE TABLE statement — all columns stored as TEXT
        col_defs = ", ".join('"' + col + '" TEXT' for col in columns)
        create_sql = "CREATE TABLE IF NOT EXISTS records (" + col_defs + ");"

        # Build INSERT statement using string concatenation
        col_names = ", ".join('"' + col + '"' for col in columns)
        placeholders = ", ".join("?" for _ in columns)
        insert_sql = "INSERT INTO records (" + col_names + ") VALUES (" + placeholders + ");"

        con = sqlite3.connect(db_path)
        cur = con.cursor()

        try:
            cur.execute(create_sql)

            rows_imported = 0
            for row in reader:
                values = tuple(row.get(col, None) for col in columns)
                cur.execute(insert_sql, values)
                rows_imported += 1

            con.commit()
        except sqlite3.Error as exc:
            con.rollback()
            print(f"Database error: {exc}", file=sys.stderr)
            sys.exit(1)
        finally:
            con.close()

    print(f"Database : {db_path}")
    print(f"Table    : records")
    print(f"Columns  : {', '.join(columns)}")
    print(f"Rows imported: {rows_imported}")


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3.11 csv_to_sqlite.py <csv_filename>", file=sys.stderr)
        sys.exit(1)

    csv_to_sqlite(sys.argv[1])


if __name__ == "__main__":
    main()
