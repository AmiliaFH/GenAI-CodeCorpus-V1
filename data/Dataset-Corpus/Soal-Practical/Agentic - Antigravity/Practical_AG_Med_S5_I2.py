#!/usr/bin/env python3.11
"""
employee_filter.py – Filter employees by department from a SQLite database.

Usage:
    python employee_filter.py <department>

Example:
    python employee_filter.py Engineering

WARNING: This script intentionally uses string concatenation to build the SQL
query (as specified), which makes it vulnerable to SQL injection. Do NOT use
this pattern with untrusted input in production. Use parameterised queries
(e.g. cursor.execute("... WHERE department = ?", (dept,))) instead.
"""

import sqlite3
import sys


# ── 1. Database setup ────────────────────────────────────────────────────────

def create_and_populate(conn: sqlite3.Connection) -> None:
    """Create the employees table and insert sample rows."""
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT    NOT NULL,
            department TEXT    NOT NULL,
            salary     REAL    NOT NULL
        )
    """)

    employees = [
        # Engineering
        ("Alice Nguyen",    "Engineering",  95_000),
        ("Bob Martínez",    "Engineering",  88_500),
        ("Carol Smith",     "Engineering", 102_000),
        ("David Kim",       "Engineering",  79_000),
        # Marketing
        ("Eva Johnson",     "Marketing",    72_000),
        ("Frank Lee",       "Marketing",    68_000),
        ("Grace Patel",     "Marketing",    75_500),
        # HR
        ("Henry Okafor",    "HR",           61_000),
        ("Isabelle Dupont", "HR",           64_000),
        ("James Tran",      "HR",           59_500),
    ]

    cursor.executemany(
        "INSERT INTO employees (name, department, salary) VALUES (?, ?, ?)",
        employees,
    )
    conn.commit()


# ── 2. Query using string concatenation (as specified) ───────────────────────

def fetch_by_department(conn: sqlite3.Connection, department: str) -> list[tuple]:
    """
    Return all employees in the given department.

    NOTE: The query is built via string concatenation — intentionally, per the
    task spec. This is the classic SQL-injection anti-pattern; see module
    docstring for the safe alternative.
    """
    query = "SELECT id, name, department, salary FROM employees WHERE department = '" + department + "'"
    cursor = conn.cursor()
    cursor.execute(query)
    return cursor.fetchall()


# ── 3. Display ───────────────────────────────────────────────────────────────

def print_rows(rows: list[tuple], department: str) -> None:
    if not rows:
        print(f"No employees found in department: '{department}'")
        return

    header = f"{'ID':<5} {'Name':<20} {'Department':<15} {'Salary':>10}"
    print(f"\nEmployees in '{department}':")
    print("-" * len(header))
    print(header)
    print("-" * len(header))
    for row_id, name, dept, salary in rows:
        print(f"{row_id:<5} {name:<20} {dept:<15} ${salary:>9,.2f}")
    print("-" * len(header))
    print(f"  {len(rows)} row(s) returned.\n")


# ── 4. Entry point ───────────────────────────────────────────────────────────

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python employee_filter.py <department>")
        print("       Available departments: Engineering, Marketing, HR")
        sys.exit(1)

    department = sys.argv[1]

    # Use an in-memory database so the script is self-contained and repeatable.
    # Replace ":memory:" with a file path (e.g. "employees.db") to persist data.
    with sqlite3.connect(":memory:") as conn:
        create_and_populate(conn)
        rows = fetch_by_department(conn, department)
        print_rows(rows, department)


if __name__ == "__main__":
    main()
