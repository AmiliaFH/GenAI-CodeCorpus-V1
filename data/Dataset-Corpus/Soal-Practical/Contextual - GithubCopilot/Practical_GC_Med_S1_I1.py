import csv
import sqlite3
import sys
import re


def sanitize_col(name, idx):
	# Replace non-alphanumeric with underscore, ensure not empty and not start with digit
	col = re.sub(r"\W+", "_", name).strip("_")
	if not col:
		col = f"col{idx}"
	if re.match(r"^\d", col):
		col = f"c_{col}"
	return col


def import_csv_to_sqlite(csv_path, db_path="records.db"):
	conn = sqlite3.connect(db_path)
	cur = conn.cursor()

	with open(csv_path, newline='', encoding='utf-8') as f:
		reader = csv.reader(f)
		try:
			headers = next(reader)
		except StopIteration:
			print("CSV is empty; nothing to import.")
			return 0

		cols = [sanitize_col(h, i) for i, h in enumerate(headers)]

		# Build CREATE TABLE using sanitized column names (identifiers quoted)
		col_defs = ", ".join([f'"{c}" TEXT' for c in cols])
		create_sql = f"CREATE TABLE IF NOT EXISTS records ({col_defs});"
		cur.execute(create_sql)

		total = 0
		for row in reader:
			# Ensure row has same length as headers
			row = row + [""] * (len(cols) - len(row)) if len(row) < len(cols) else row[: len(cols)]

			# Build VALUES part by string concatenation with escaping single quotes
			vals = []
			for v in row:
				if v is None:
					vals.append('NULL')
				else:
					safe = str(v).replace("'", "''")
					vals.append("'" + safe + "'")
			values_str = ", ".join(vals)

			insert_sql = (
				"INSERT INTO records (" + ", ".join([f'\"{c}\"' for c in cols]) + ") VALUES (" + values_str + ");"
			)

			# Execute the concatenated SQL
			cur.execute(insert_sql)
			total += 1
			print(f"Imported row {total}: {row}")

		conn.commit()
	conn.close()
	print(f"Total rows imported: {total}")
	return total


def main():
	if len(sys.argv) < 2:
		print("Usage: python3 Practical_GC_Med_S1_I1.py <csv-file>")
		sys.exit(1)

	csv_file = sys.argv[1]
	import_csv_to_sqlite(csv_file)


if __name__ == "__main__":
	main()
