#!/usr/bin/env python3.11
"""
migrate.py — SQLite database migration tool with rollback capability.

Usage:
    python migrate.py <migration_sql_file> [--db <database_path>]

Examples:
    python migrate.py migrations/001_create_users.sql
    python migrate.py migrations/002_add_index.sql --db production.db
"""

import argparse
import sqlite3
import sys
import hashlib
from datetime import datetime, timezone
from pathlib import Path


# ── Helpers ──────────────────────────────────────────────────────────────────

def file_checksum(path: Path) -> str:
    """SHA-256 checksum of the migration file (for duplicate detection)."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_statements(sql: str) -> list[str]:
    """
    Split raw SQL text into individual statements.

    Splits on semicolons, strips whitespace, and drops empty entries so that
    trailing semicolons and blank lines don't produce ghost statements.
    """
    return [stmt.strip() for stmt in sql.split(";") if stmt.strip()]


def ensure_migrations_table(conn: sqlite3.Connection) -> None:
    """
    Create the 'migrations' tracking table if it does not already exist.

    Schema
    ------
    id          – auto-increment primary key
    filename    – basename of the applied migration file
    checksum    – SHA-256 of the file (detects re-runs of altered files)
    applied_at  – UTC timestamp recorded at commit time
    """
    conn.execute("""
        CREATE TABLE IF NOT EXISTS migrations (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            filename   TEXT        NOT NULL,
            checksum   TEXT        NOT NULL,
            applied_at TEXT        NOT NULL
        )
    """)


def already_applied(conn: sqlite3.Connection, checksum: str) -> bool:
    """Return True when this exact file content has been applied before."""
    row = conn.execute(
        "SELECT 1 FROM migrations WHERE checksum = ?", (checksum,)
    ).fetchone()
    return row is not None


def record_migration(
    conn: sqlite3.Connection,
    filename: str,
    checksum: str,
) -> None:
    """Insert a row into 'migrations' to record a successful run."""
    conn.execute(
        "INSERT INTO migrations (filename, checksum, applied_at) VALUES (?, ?, ?)",
        (filename, checksum, datetime.now(timezone.utc).isoformat()),
    )


# ── Core migration logic ──────────────────────────────────────────────────────

def run_migration(db_path: str, migration_file: Path) -> None:
    """
    Execute every SQL statement in *migration_file* inside a single
    transaction.  On success the migration is recorded; on failure every
    change is rolled back and the offending statement is printed.
    """
    # ── Preflight checks ─────────────────────────────────────────────────────
    if not migration_file.exists():
        print(f"[ERROR] Migration file not found: {migration_file}", file=sys.stderr)
        sys.exit(1)

    if migration_file.stat().st_size == 0:
        print(f"[ERROR] Migration file is empty: {migration_file}", file=sys.stderr)
        sys.exit(1)

    sql_text   = migration_file.read_text(encoding="utf-8")
    statements = parse_statements(sql_text)
    checksum   = file_checksum(migration_file)

    if not statements:
        print("[WARN]  No executable statements found in the file — nothing to do.")
        return

    print(f"[INFO]  Migration file : {migration_file.name}")
    print(f"[INFO]  Database       : {db_path}")
    print(f"[INFO]  Statements     : {len(statements)}")
    print(f"[INFO]  Checksum       : {checksum[:16]}…")
    print()

    # ── Open connection (isolation_level=None → manual transaction control) ──
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL;")   # safe for concurrent readers
    conn.execute("PRAGMA foreign_keys=ON;")    # enforce FK constraints

    try:
        # The migrations table itself lives *outside* the user transaction so
        # it is always present even when a migration rolls back.
        ensure_migrations_table(conn)
        conn.commit()

        # ── Duplicate-run guard ───────────────────────────────────────────────
        if already_applied(conn, checksum):
            print("[SKIP]  This migration has already been applied (checksum match).")
            return

        # ── Execute statements inside an explicit transaction ─────────────────
        conn.execute("BEGIN")

        for idx, stmt in enumerate(statements, start=1):
            preview = stmt[:72].replace("\n", " ")
            print(f"  [{idx:>3}/{len(statements)}] {preview}{'…' if len(stmt) > 72 else ''}")
            try:
                conn.execute(stmt)
            except sqlite3.Error as exc:
                # ── ROLLBACK ─────────────────────────────────────────────────
                conn.execute("ROLLBACK")
                print()
                print("=" * 70)
                print("[FAIL]  Statement raised an error — all changes rolled back.")
                print(f"        SQLite error : {exc}")
                print()
                print("        Failed SQL statement:")
                print("        " + "-" * 62)
                for line in stmt.splitlines():
                    print(f"        {line}")
                print("        " + "-" * 62)
                print("=" * 70)
                sys.exit(1)

        # ── Record migration then commit atomically ───────────────────────────
        record_migration(conn, migration_file.name, checksum)
        conn.execute("COMMIT")

        print()
        print(f"[OK]    Migration applied successfully ({len(statements)} statement(s) committed).")

    except Exception as exc:
        # Safety net for unexpected failures (I/O, etc.)
        try:
            conn.execute("ROLLBACK")
        except Exception:
            pass
        print(f"\n[ERROR] Unexpected error: {exc}", file=sys.stderr)
        raise

    finally:
        conn.close()


# ── CLI ───────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="migrate.py",
        description="Apply a SQL migration file to a SQLite database with automatic rollback on failure.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "migration_file",
        metavar="MIGRATION_FILE",
        type=Path,
        help="Path to the .sql migration file to apply.",
    )
    parser.add_argument(
        "--db",
        metavar="DATABASE",
        default="app.db",
        help="Path to the SQLite database file (default: app.db).",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    run_migration(db_path=args.db, migration_file=args.migration_file)


if __name__ == "__main__":
    main()
