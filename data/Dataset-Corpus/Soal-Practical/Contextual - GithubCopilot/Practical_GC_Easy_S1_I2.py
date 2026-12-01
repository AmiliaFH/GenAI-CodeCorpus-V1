"""
Task: Read and parse a CSV file to compute descriptive statistics.
Description: Read 'data.csv', parse numeric columns, compute mean, median, and standard deviation for each, and print results.
Requirements:
	- Use csv and statistics modules (standard library only)
	- Handle missing values gracefully
	- Print column name with each statistic
"""
import csv
import statistics


def is_number(s: str) -> bool:
	if s is None:
		return False
	s = s.strip()
	if s == "":
		return False
	try:
		float(s)
		return True
	except ValueError:
		return False


def parse_csv_numeric_columns(path: str):
	"""Read CSV and return a dict mapping column -> list of floats for numeric values."""
	try:
		with open(path, newline="") as f:
			reader = csv.DictReader(f)
			if reader.fieldnames is None:
				print(f"No columns found in '{path}'.")
				return {}

			cols = {name: [] for name in reader.fieldnames}
			for row in reader:
				for name in reader.fieldnames:
					val = row.get(name)
					if is_number(val):
						cols[name].append(float(val))

			# Filter out columns that had no numeric values
			numeric_cols = {k: v for k, v in cols.items() if v}
			return numeric_cols
	except FileNotFoundError:
		print(f"File not found: {path}")
		return {}


def print_statistics_for_columns(cols: dict):
	if not cols:
		print("No numeric columns to analyze.")
		return

	for name, values in cols.items():
		try:
			mean = statistics.mean(values)
			median = statistics.median(values)
			# Use population stddev so single-value columns yield 0.0
			stddev = statistics.pstdev(values)
			print(f"Column '{name}': mean={mean}, median={median}, stddev={stddev}")
		except statistics.StatisticsError as e:
			print(f"Column '{name}': could not compute statistics ({e})")


def main():
	path = "data.csv"
	cols = parse_csv_numeric_columns(path)
	print_statistics_for_columns(cols)


if __name__ == "__main__":
	main()

