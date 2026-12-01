#!/usr/bin/env python3.11
"""
migrate.py — SQLite database migration tool with rollback capability.

Usage:
    python migrate.py <migration_sql_file> [--db <database_path>]

Examples:
    python migrate.py migrations/v1.sql
    python migrate.py migrations/v1.sql --db myapp.db

Why isolation_level=None?
    Python's sqlite3 module normally auto-commits DDL statements (CREATE TABLE,
    DROP TABLE, etc.) before they can be rolled back.  Setting isolation_level=None
    switches the connection into autocommit mode and lets us issue an explicit
    BEGIN … ROLLBACK that covers *all* statement types, including DDL.
"""

import argparse
import hashlib
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path


# ── Helpers ───────────────────────────────────────────────────────────────────

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def parse_statements(sql: str) -> list[str]:
    """Split SQL text on semicolons, returning only non-empty statements."""
    return [s.strip() for s in sql.split(";") if s.strip()]


def _connect(db_path: Path) -> sqlite3.Connection:
    """
    Open the database in manual-transaction mode (isolation_level=None).
    This lets us wrap DDL *and* DML together in a single explicit transaction
    that can be fully rolled back on failure.
    """
    conn = sqlite3.connect(db_path, isolation_level=None)
    conn.execute("PRAGMA journal_mode=WAL")   # safer for concurrent access
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def ensure_migrations_table(conn: sqlite3.Connection) -> None:
    """
    Create the migrations tracking table if absent.
    Runs in its own committed transaction so it survives a later rollback.
    """
    conn.execute("BEGIN")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS migrations (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            filename    TEXT    NOT NULL,
            checksum    TEXT    NOT NULL UNIQUE,
            statement   TEXT    NOT NULL,
            applied_at  TEXT    NOT NULL
        )
    """)
    conn.execute("COMMIT")


def already_applied(conn: sqlite3.Connection, checksum: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM migrations WHERE checksum = ?", (checksum,)
    ).fetchone()
    return row is not None


def record_migration(
    conn: sqlite3.Connection,
    filename: str,
    checksum: str,
    statement: str,
) -> None:
    applied_at = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "INSERT INTO migrations (filename, checksum, statement, applied_at) "
        "VALUES (?, ?, ?, ?)",
        (filename, checksum, statement, applied_at),
    )


# ── Core migration logic ──────────────────────────────────────────────────────

def run_migration(sql_path: Path, db_path: Path) -> None:
    if not sql_path.exists():
        sys.exit(f"[ERROR] Migration file not found: {sql_path}")

    raw_sql = sql_path.read_text(encoding="utf-8")
    statements = parse_statements(raw_sql)

    if not statements:
        print("[WARN]  No SQL statements found — nothing to do.")
        return

    print(f"[INFO]  Database  : {db_path}")
    print(f"[INFO]  Migration : {sql_path}")
    print(f"[INFO]  Statements: {len(statements)}")
    print()

    conn = _connect(db_path)

    try:
        # Bootstrap: create the migrations table in its own transaction so it
        # persists even if the migration below is rolled back.
        ensure_migrations_table(conn)

        # ── Begin the migration transaction ───────────────────────────────────
        conn.execute("BEGIN")

        skipped = 0
        applied = 0
        failed_stmt: str | None = None
        failed_exc: Exception | None = None

        for idx, stmt in enumerate(statements, start=1):
            checksum = sha256(stmt)
            label = f"[{idx}/{len(statements)}]"

            if already_applied(conn, checksum):
                print(f"  {label} SKIP  (already applied) — {stmt[:72]}…")
                skipped += 1
                continue

            try:
                conn.execute(stmt)
                record_migration(conn, sql_path.name, checksum, stmt)
                print(f"  {label} OK    — {stmt[:72]}{'…' if len(stmt) > 72 else ''}")
                applied += 1

            except sqlite3.Error as exc:
                failed_stmt = stmt
                failed_exc = exc
                break   # exit loop; rollback below

        if failed_stmt is not None:
            conn.execute("ROLLBACK")
            print()
            print("━" * 72)
            print("[FAIL]  Migration aborted — rolling back all changes.")
            print(f"[FAIL]  Error    : {failed_exc}")
            print(f"[FAIL]  Statement ({label}):")
            print()
            print(failed_stmt)
            print("━" * 72)
            print()
            print("[INFO]  All changes have been rolled back. Database is unchanged.")
            sys.exit(1)

        conn.execute("COMMIT")
        print()
        print(f"[OK]    Migration complete — {applied} applied, {skipped} skipped.")

    except Exception:
        # Safety net: roll back and re-raise for unexpected errors.
        try:
            conn.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        raise

    finally:
        conn.close()


# ── CLI ───────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="migrate.py",
        description="Apply a SQL migration file to a SQLite database with "
                    "automatic rollback on failure.",
    )
    parser.add_argument(
        "migration_file",
        type=Path,
        help="Path to the .sql migration file",
    )
    parser.add_argument(
        "--db",
        metavar="DATABASE",
        type=Path,
        default=Path("app.db"),
        help="Path to the SQLite database (default: app.db)",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    run_migration(sql_path=args.migration_file, db_path=args.db)


if __name__ == "__main__":
    main()
