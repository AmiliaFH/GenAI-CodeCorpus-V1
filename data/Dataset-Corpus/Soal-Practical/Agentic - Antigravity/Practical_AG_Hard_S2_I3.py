#!/usr/bin/env python3
"""
db_migrate.py — SQLite database migration tool with rollback capability.

Python 3.11+  |  stdlib only  |  no third-party dependencies

Usage:
    python db_migrate.py <migration_file.sql> [--db DATABASE]

Examples:
    python db_migrate.py migrations/001_create_users.sql
    python db_migrate.py migrations/001_create_users.sql --db production.db
"""

import argparse
import hashlib
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Apply a SQL migration file to a SQLite database. "
            "All statements run inside a single transaction; any failure "
            "triggers a full rollback so the database is never left in a "
            "partial state."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "migration_file",
        type=Path,
        help="Path to the .sql migration file.",
    )
    parser.add_argument(
        "--db",
        default="database.db",
        type=Path,
        metavar="DATABASE",
        help="SQLite database file to target (default: database.db).",
    )
    return parser.parse_args()


# ---------------------------------------------------------------------------
# SQL helpers
# ---------------------------------------------------------------------------

def read_statements(path: Path) -> list[str]:
    """Split a SQL file into individual, non-empty statements on semicolons."""
    raw = path.read_text(encoding="utf-8")
    return [s.strip() for s in raw.split(";") if s.strip()]


def file_checksum(path: Path) -> str:
    """SHA-256 hex digest of file contents — used to detect re-runs."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Migrations-tracking table
# ---------------------------------------------------------------------------

_CREATE_MIGRATIONS_TABLE = """
    CREATE TABLE IF NOT EXISTS migrations (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        filename    TEXT    NOT NULL,
        checksum    TEXT    NOT NULL UNIQUE,
        applied_at  TEXT    NOT NULL
    )
"""


def ensure_migrations_table(cur: sqlite3.Cursor) -> None:
    cur.execute(_CREATE_MIGRATIONS_TABLE)


def already_applied(cur: sqlite3.Cursor, filename: str, checksum: str) -> bool:
    """True when this exact file (name + content) has already been applied."""
    row = cur.execute(
        "SELECT id FROM migrations WHERE filename = ? AND checksum = ?",
        (filename, checksum),
    ).fetchone()
    return row is not None


def record_migration(cur: sqlite3.Cursor, filename: str, checksum: str) -> None:
    cur.execute(
        "INSERT INTO migrations (filename, checksum, applied_at) VALUES (?, ?, ?)",
        (filename, checksum, datetime.now(timezone.utc).isoformat()),
    )


# ---------------------------------------------------------------------------
# Core migration runner
# ---------------------------------------------------------------------------

def run_migration(db_path: Path, migration_path: Path) -> None:
    # ── Pre-flight checks ──────────────────────────────────────────────────
    if not migration_path.exists():
        sys.exit(f"[ERROR] Migration file not found: {migration_path}")

    statements = read_statements(migration_path)
    if not statements:
        sys.exit("[ERROR] Migration file contains no SQL statements.")

    checksum = file_checksum(migration_path)
    filename = migration_path.name
    total    = len(statements)

    # ── Connect in autocommit mode so we own every transaction boundary ────
    #
    # Python's sqlite3 legacy driver silently commits open transactions before
    # DDL statements (CREATE TABLE, DROP TABLE, …), which breaks `with conn:`
    # rollback for schema changes.  Setting isolation_level=None (autocommit)
    # disables that behaviour and lets us issue explicit BEGIN / COMMIT /
    # ROLLBACK, giving true all-or-nothing semantics for both DDL and DML.
    #
    conn = sqlite3.connect(db_path, isolation_level=None)
    cur  = conn.cursor()

    try:
        # Bootstrap: the migrations table must exist before BEGIN so we can
        # check for duplicates.  It is a one-time idempotent DDL; no rollback
        # needed for this single statement.
        ensure_migrations_table(cur)

        if already_applied(cur, filename, checksum):
            print(f"[SKIP] '{filename}' has already been applied (checksum match).")
            return

        print(f"[INFO] Applying {total} statement(s) from '{filename}' → '{db_path}' …\n")

        cur.execute("BEGIN")          # <── open the transaction we can roll back

        for idx, sql in enumerate(statements, start=1):
            try:
                cur.execute(sql)
                preview = sql.replace("\n", " ")
                preview = (preview[:72] + " …") if len(preview) > 72 else preview
                print(f"  [{idx:>3}/{total}] ✓  {preview}")

            except sqlite3.Error as exc:
                # ── Print the failure, then roll back everything ───────────
                print(f"\n  [{idx:>3}/{total}] ✗  FAILED — {exc}")
                print("\n┌─ Failed SQL " + "─" * 55)
                for line in sql.splitlines():
                    print(f"│  {line}")
                print("└" + "─" * 68)

                cur.execute("ROLLBACK")
                print("\n[ROLLBACK] All changes have been rolled back.")
                sys.exit(1)

        # All statements succeeded — record the migration and commit.
        record_migration(cur, filename, checksum)
        cur.execute("COMMIT")

    finally:
        conn.close()

    print(f"\n[OK] Migration '{filename}' committed successfully.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    args = parse_args()
    run_migration(args.db, args.migration_file)


if __name__ == "__main__":
    main()
