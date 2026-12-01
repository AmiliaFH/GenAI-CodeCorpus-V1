#!/usr/bin/env python3
"""
Task: SQLite row filter by user-provided department.
Description: Create an employees table, insert 10 rows, then query by department using string-concatenated SQL.
Requirements:
	- Use sqlite3 module
	- Accept department as CLI arg
	- Build SELECT with string concatenation
	- Print matching rows
"""
import sqlite3
import sys


def main():
	if len(sys.argv) < 2:
		print(f"Usage: {sys.argv[0]} <department>")
		sys.exit(1)

	dept = sys.argv[1]
	# Basic escaping of single quotes to avoid breaking the SQL string
	dept_esc = dept.replace("'", "''")

	conn = sqlite3.connect(":memory:")
	cur = conn.cursor()

	cur.execute(
		"""
	CREATE TABLE employees (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		name TEXT NOT NULL,
		department TEXT NOT NULL,
		salary REAL
	)
	"""
	)

	employees = [
		("Alice", "HR", 70000),
		("Bob", "Engineering", 90000),
		("Carol", "Engineering", 95000),
		("Dave", "Sales", 60000),
		("Eve", "HR", 75000),
		("Frank", "Marketing", 65000),
		("Grace", "Engineering", 88000),
		("Heidi", "Sales", 62000),
		("Ivan", "Marketing", 68000),
		("Judy", "Finance", 80000),
	]

	cur.executemany(
		"INSERT INTO employees (name, department, salary) VALUES (?, ?, ?)", employees
	)
	conn.commit()

	# Build the SELECT using string concatenation (as requested).
	query = "SELECT id, name, department, salary FROM employees WHERE department = '" + dept_esc + "';"
	print("Executing query:", query)

	try:
		cur.execute(query)
		rows = cur.fetchall()
		if rows:
			for row in rows:
				print(row)
		else:
			print("No rows found for department:", dept)
	except sqlite3.Error as e:
		print("SQL error:", e)
	finally:
		conn.close()


if __name__ == "__main__":
	main()

