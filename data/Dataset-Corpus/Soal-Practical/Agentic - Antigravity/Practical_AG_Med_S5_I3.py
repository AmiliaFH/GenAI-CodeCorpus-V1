#!/usr/bin/env python3.11
"""
filter_employees.py
Usage: python filter_employees.py <department>
Example: python filter_employees.py Engineering
"""

import sqlite3
import sys


# ── 1. Database setup ────────────────────────────────────────────────────────

def create_and_populate(conn: sqlite3.Connection) -> None:
    """Create the employees table and insert sample rows."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id         INTEGER PRIMARY KEY,
            name       TEXT    NOT NULL,
            department TEXT    NOT NULL,
            salary     REAL    NOT NULL
        )
    """)

    sample_rows = [
        # Engineering (4 employees)
        (1,  "Alice Nguyen",    "Engineering", 95_000),
        (2,  "Bob Martinez",    "Engineering", 88_500),
        (3,  "Carol Smith",     "Engineering", 102_000),
        (4,  "David Kim",       "Engineering", 91_250),
        # Marketing (3 employees)
        (5,  "Eva Johnson",     "Marketing",   74_000),
        (6,  "Frank Lee",       "Marketing",   68_750),
        (7,  "Grace Patel",     "Marketing",   79_500),
        # HR (3 employees)
        (8,  "Henry Wilson",    "HR",           62_000),
        (9,  "Irene Thompson",  "HR",           58_500),
        (10, "James O'Brien",   "HR",           65_000),
    ]

    conn.executemany(
        "INSERT OR IGNORE INTO employees (id, name, department, salary) VALUES (?, ?, ?, ?)",
        sample_rows,
    )
    conn.commit()


# ── 2. Query ─────────────────────────────────────────────────────────────────

def fetch_by_department(conn: sqlite3.Connection, department: str) -> list[tuple]:
    """
    Build a SELECT query via string concatenation and return matching rows.

    NOTE: String concatenation is used here as required by the task spec.
    In production code, always use parameterised queries (? placeholders)
    to prevent SQL injection.
    """
    query = "SELECT id, name, department, salary FROM employees WHERE department = '" + department + "'"
    cursor = conn.execute(query)
    return cursor.fetchall()


# ── 3. Display ───────────────────────────────────────────────────────────────

def print_rows(rows: list[tuple], department: str) -> None:
    if not rows:
        print(f"No employees found in department: '{department}'")
        return

    header = f"{'ID':<5} {'Name':<20} {'Department':<15} {'Salary':>10}"
    divider = "-" * len(header)
    print(f"\nEmployees in '{department}' ({len(rows)} found)")
    print(divider)
    print(header)
    print(divider)
    for emp_id, name, dept, salary in rows:
        print(f"{emp_id:<5} {name:<20} {dept:<15} ${salary:>9,.2f}")
    print(divider)


# ── 4. Entry point ───────────────────────────────────────────────────────────

def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python filter_employees.py <department>")
        print("Available departments: Engineering, Marketing, HR")
        sys.exit(1)

    department = sys.argv[1]

    # Use an in-memory database so the script is fully self-contained
    with sqlite3.connect(":memory:") as conn:
        create_and_populate(conn)
        rows = fetch_by_department(conn, department)
        print_rows(rows, department)


if __name__ == "__main__":
    main()
