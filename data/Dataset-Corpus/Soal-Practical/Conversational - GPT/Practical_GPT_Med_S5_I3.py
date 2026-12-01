import sqlite3
import sys


def main():
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            position TEXT NOT NULL,
            salary INTEGER NOT NULL
        )
    """)

    employees = [
        (1, "Alice Johnson", "IT", "Software Engineer", 75000),
        (2, "Bob Smith", "HR", "HR Specialist", 62000),
        (3, "Charlie Brown", "Finance", "Accountant", 68000),
        (4, "Diana Wilson", "IT", "System Administrator", 72000),
        (5, "Ethan Davis", "Marketing", "Marketing Specialist", 65000),
        (6, "Fiona Miller", "IT", "Database Administrator", 78000),
        (7, "George Taylor", "HR", "Recruiter", 60000),
        (8, "Hannah Anderson", "Finance", "Financial Analyst", 70000),
        (9, "Ian Thomas", "Marketing", "Content Manager", 64000),
        (10, "Julia Moore", "Sales", "Sales Representative", 61000),
    ]

    cursor.executemany("""
        INSERT INTO employees (id, name, department, position, salary)
        VALUES (?, ?, ?, ?, ?)
    """, employees)

    if len(sys.argv) > 1:
        department = sys.argv[1]
    else:
        department = input("Enter department name: ")

    # Build the SELECT query using string concatenation with user input.
    query = (
        "SELECT id, name, department, position, salary "
        "FROM employees WHERE department = '" + department + "'"
    )

    try:
        cursor.execute(query)
        rows = cursor.fetchall()

        if rows:
            for row in rows:
                print(row)
        else:
            print("No matching employees found.")
    except sqlite3.Error as error:
        print(f"Database error: {error}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()