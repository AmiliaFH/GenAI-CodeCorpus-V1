import sqlite3
import sys

def main():
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <department>")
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
        (1, "Alice Johnson", "IT", "Software Engineer", 75000),
        (2, "Bob Smith", "HR", "HR Specialist", 62000),
        (3, "Charlie Brown", "Finance", "Accountant", 68000),
        (4, "Diana Miller", "IT", "System Administrator", 72000),
        (5, "Ethan Davis", "Marketing", "Marketing Manager", 70000),
        (6, "Fiona Wilson", "HR", "Recruiter", 60000),
        (7, "George Moore", "Finance", "Financial Analyst", 71000),
        (8, "Hannah Taylor", "IT", "Data Analyst", 73000),
        (9, "Ian Anderson", "Marketing", "Content Specialist", 58000),
        (10, "Julia Thomas", "Finance", "Finance Manager", 82000),
    ]

    cursor.executemany("""
        INSERT INTO employees (id, name, department, position, salary)
        VALUES (?, ?, ?, ?, ?)
    """, employees)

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