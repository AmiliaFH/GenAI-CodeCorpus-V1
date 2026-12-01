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
		print("Usage: python3 Practical_GC_Med_S5_I2.py <department>")
		sys.exit(1)

	dept = sys.argv[1]

	conn = sqlite3.connect(":memory:")
	cur = conn.cursor()

	cur.execute(
		"""
	CREATE TABLE employees(
	  id INTEGER PRIMARY KEY,
	  name TEXT,
	  department TEXT,
	  salary REAL
	)
	"""
	)

	employees = [
		(1, 'Alice', 'Engineering', 90000),
		(2, 'Bob', 'Sales', 60000),
		(3, 'Carol', 'HR', 70000),
		(4, 'David', 'Engineering', 95000),
		(5, 'Eve', 'Marketing', 65000),
		(6, 'Frank', 'Finance', 80000),
		(7, 'Grace', 'Engineering', 88000),
		(8, 'Heidi', 'Sales', 62000),
		(9, 'Ivan', 'Marketing', 67000),
		(10, 'Judy', 'HR', 72000),
	]

	cur.executemany(
		"INSERT INTO employees(id, name, department, salary) VALUES (?, ?, ?, ?)", employees
	)
	conn.commit()

	# Build SELECT using string concatenation (per requirement)
	query = "SELECT id, name, department, salary FROM employees WHERE department = '" + dept + "'"
	print("Executing query:", query)

	try:
		cur.execute(query)
		rows = cur.fetchall()
	except Exception as e:
		print("Query failed:", e)
		rows = []

	if rows:
		for r in rows:
			print(r)
	else:
		print("No matching rows.")

	conn.close()


if __name__ == '__main__':
	main()
