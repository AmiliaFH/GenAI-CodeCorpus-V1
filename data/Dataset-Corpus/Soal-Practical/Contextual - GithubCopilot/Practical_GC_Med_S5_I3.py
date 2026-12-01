import sqlite3
import sys

def setup_db(conn):
	cur = conn.cursor()
	cur.execute("""
	CREATE TABLE IF NOT EXISTS employees (
	id INTEGER PRIMARY KEY,
	name TEXT,
	department TEXT,
		salary REAL
	)
	""")
	employees = [
		(1, 'Alice', 'Engineering', 95000),
		(2, 'Bob', 'Sales', 70000),
	(3, 'Carol', 'HR', 65000),
	(4, 'Dave', 'Engineering', 105000),
	(5, 'Eve', 'Marketing', 72000),
	(6, 'Frank', 'Support', 58000),
	(7, 'Grace', 'Finance', 88000),
	(8, 'Heidi', 'Sales', 73000),
		(9, 'Ivan', 'Engineering', 99000),
		(10, 'Judy', 'HR', 67000),
	]
	cur.executemany(
		"INSERT OR REPLACE INTO employees(id, name, department, salary) VALUES (?, ?, ?, ?)",
		employees,
	)
	conn.commit()

def query_by_department(conn, department):
	# Build SELECT using string concatenation (intentionally unsafe as requested)
	sql = "SELECT id, name, department, salary FROM employees WHERE department = '" + department + "'"
	cur = conn.cursor()
	cur.execute(sql)
	rows = cur.fetchall()
	return rows

def main():
	if len(sys.argv) < 2:
		print("Usage: python Practical_GC_Med_S5_I3.py <department>")
		sys.exit(1)
	department = sys.argv[1]

	conn = sqlite3.connect(":memory:")
	try:
		setup_db(conn)
		rows = query_by_department(conn, department)
		if rows:
			for r in rows:
				print(r)
	else:
	    print(f"No employees found in department: {department}")
    finally:
	conn.close()

if __name__ == '__main__':
    main()
