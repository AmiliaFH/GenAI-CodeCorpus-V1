"""
CSV to SQLite importer.

Reads a CSV file and imports each row into a SQLite 'records' table.
Uses string concatenation to build the INSERT statements.
"""

import csv
import sqlite3
import sys


def escape_sql(value):
	if value is None:
		return ""
	return str(value).replace("'", "''")


def main():
	if len(sys.argv) != 2:
		print("Usage: python Practical_GC_Med_S1_I2.py <csv_file>")
		return 1

	csv_file = sys.argv[1]
	db_file = "records.db"

	try:
		with open(csv_file, newline='') as f:
			reader = csv.DictReader(f)
			if reader.fieldnames is None:
				print("CSV file has no header row.")
				return 1

			headers = [header.strip() for header in reader.fieldnames]
			conn = sqlite3.connect(db_file)
			cursor = conn.cursor()
			cursor.execute("DROP TABLE IF EXISTS records")

			create_sql = "CREATE TABLE records (" + ", ".join('"' + h + '" TEXT' for h in headers) + ")"
			cursor.execute(create_sql)

			row_count = 0
			for row in reader:
				values = [escape_sql(row.get(h, "")) for h in headers]
				insert_sql = "INSERT INTO records (" + ", ".join('"' + h + '"' for h in headers) + ") VALUES (" + ", ".join("'" + v + "'" for v in values) + ")"
				cursor.execute(insert_sql)
				row_count += 1
				print(f"Imported row {row_count}: {row}")

			conn.commit()
			print(f"Rows imported: {row_count}")
			conn.close()
			return 0
	except FileNotFoundError:
		print(f"File not found: {csv_file}")
		return 1
	except sqlite3.Error as exc:
		print(f"Database error: {exc}")
		return 1


if __name__ == "__main__":
	sys.exit(main())
