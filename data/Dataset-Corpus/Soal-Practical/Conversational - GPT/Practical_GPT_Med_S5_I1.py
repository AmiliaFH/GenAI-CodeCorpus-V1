#!/usr/bin/env python3

import sqlite3
import sys


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <department>")
        sys.exit(1)

    department = sys.argv[1]

    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            position TEXT NOT NULL,
            salary REAL NOT NULL
        )
    """)

    employees = [
        (1, "Alice Johnson", "Engineering", "Software Engineer", 75000),
        (2, "Bob Smith", "Engineering", "DevOps Engineer", 80000),
        (3, "Carol Williams", "HR", "HR Specialist", 60000),
        (4, "David Brown", "Marketing", "Marketing Manager", 72000),
        (5, "Eva Davis", "Finance", "Financial Analyst", 68000),
        (6, "Frank Miller", "Engineering", "QA Engineer", 65000),
        (7, "Grace Wilson", "HR", "Recruiter", 58000),
        (8, "Henry Moore", "Marketing", "Content Specialist", 55000),
        (9, "Ivy Taylor", "Finance", "Accountant", 62000),
        (10, "Jack Anderson", "Engineering", "Backend Developer", 78000),
    ]

    cursor.executemany("""
        INSERT INTO employees (id, name, department, position, salary)
        VALUES (?, ?, ?, ?, ?)
    """, employees)

    # Build the SELECT query using string concatenation with user input.
    query = (
        "SELECT id, name, department, position, salary "
        "FROM employees "
        "WHERE department = '" + department + "'"
    )

    try:
        cursor.execute(query)
        rows = cursor.fetchall()

        for row in rows:
            print(row)

    except sqlite3.Error as error:
        print(f"Database error: {error}")
        sys.exit(1)

    finally:
        conn.close()


if __name__ == "__main__":
    main()