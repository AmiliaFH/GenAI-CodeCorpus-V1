#!/usr/bin/env python3
"""
employee_filter.py — Filter employee rows from a SQLite database by department.

Usage:
    python employee_filter.py <department_name>

Example:
    python employee_filter.py Engineering
"""

import sqlite3
import sys


# ── Database setup ────────────────────────────────────────────────────────────

def create_and_populate(conn: sqlite3.Connection) -> None:
    """Create the employees table and insert 10 sample rows across 3 departments."""
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT    NOT NULL,
            department TEXT    NOT NULL,
            salary     REAL    NOT NULL
        )
    """)

    sample_employees = [
        # Engineering (4 rows)
        ("Alice Nguyen",    "Engineering", 95000),
        ("Bob Ramirez",     "Engineering", 88000),
        ("Carol Smith",     "Engineering", 102000),
        ("David Kim",       "Engineering", 78000),
        # Marketing (3 rows)
        ("Eva Patel",       "Marketing",   72000),
        ("Frank Okonkwo",   "Marketing",   67000),
        ("Grace Tanaka",    "Marketing",   81000),
        # Finance (3 rows)
        ("Henry Johansson", "Finance",     91000),
        ("Irene Costa",     "Finance",     85000),
        ("James Oduya",     "Finance",     99000),
    ]

    cursor.executemany(
        "INSERT INTO employees (name, department, salary) VALUES (?, ?, ?)",
        sample_employees,
    )
    conn.commit()


# ── Query ─────────────────────────────────────────────────────────────────────

def fetch_by_department(conn: sqlite3.Connection, department: str) -> list:
    """
    Build a SELECT query via string concatenation and return matching rows.

    NOTE: This intentionally uses string concatenation as required by the task
    specification.  In production code, always use parameterised queries
    (WHERE department = ?) to prevent SQL injection.
    """
    query = (
        "SELECT id, name, department, salary "
        "FROM employees "
        "WHERE department = '" + department + "'"
    )

    cursor = conn.cursor()
    cursor.execute(query)
    return cursor.fetchall()


# ── Display ───────────────────────────────────────────────────────────────────

def print_rows(rows: list, department: str) -> None:
    """Pretty-print the result rows."""
    if not rows:
        print(f"No employees found in department: '{department}'")
        return

    header = f"{'ID':<5} {'Name':<20} {'Department':<15} {'Salary':>10}"
    separator = "-" * len(header)

    print(f"\nEmployees in '{department}':")
    print(separator)
    print(header)
    print(separator)

    for row_id, name, dept, salary in rows:
        print(f"{row_id:<5} {name:<20} {dept:<15} ${salary:>10,.2f}")

    print(separator)
    print(f"Total: {len(rows)} employee(s)\n")


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python employee_filter.py <department_name>")
        print("Example: python employee_filter.py Engineering")
        sys.exit(1)

    department = sys.argv[1]

    # Use an in-memory database so the script is self-contained and repeatable.
    with sqlite3.connect(":memory:") as conn:
        create_and_populate(conn)
        rows = fetch_by_department(conn, department)
        print_rows(rows, department)


if __name__ == "__main__":
    main()
