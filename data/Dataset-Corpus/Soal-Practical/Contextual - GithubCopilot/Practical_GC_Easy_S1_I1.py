"""
Read 'data.csv', parse numeric columns, compute mean, median, and standard deviation for each,
and print results. Uses only the standard library `csv` and `statistics` modules.

Requirements handled:
	- Uses `csv` and `statistics` only
	- Skips missing or non-numeric values gracefully
	- Prints column name with each statistic
"""

import csv
import statistics


def parse_numeric_columns(path):
	try:
		with open(path, newline='') as f:
			reader = csv.DictReader(f)
			if not reader.fieldnames:
				print(f"No columns found in {path}.")
				return {}

			cols = {name: [] for name in reader.fieldnames}

			for row in reader:
				for name in reader.fieldnames:
					raw = row.get(name)
					if raw is None:
						continue
					val = raw.strip()
					if val == "":
						continue
					try:
						num = float(val)
					except ValueError:
						continue
					cols[name].append(num)

			return cols
	except FileNotFoundError:
		print(f"File not found: {path}")
		return {}


def print_descriptive_stats(cols):
	for name, values in cols.items():
		print(f"Column: {name}")
		if not values:
			print("  No valid numeric data (all values missing or non-numeric).\n")
			continue

		mean_v = statistics.mean(values)
		median_v = statistics.median(values)
		try:
			stdev_v = statistics.stdev(values)
			stdev_str = f"{stdev_v:.6f}"
		except statistics.StatisticsError:
			stdev_str = "N/A (need at least two values)"

		print(f"  Mean: {mean_v:.6f}")
		print(f"  Median: {median_v:.6f}")
		print(f"  Std Dev: {stdev_str}\n")


def main():
	path = 'data.csv'
	cols = parse_numeric_columns(path)
	if cols:
		print_descriptive_stats(cols)


if __name__ == '__main__':
	main()

