import csv
import statistics


def parse_numeric(value):
    """Convert a CSV value to float, returning None for missing or invalid values."""
    if value is None or value.strip() == "":
        return None

    try:
        return float(value.strip())
    except ValueError:
        return None


def main():
    filename = "data.csv"

    try:
        with open(filename, "r", newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)

            if reader.fieldnames is None:
                print("Error: The CSV file has no header.")
                return

            columns = {column: [] for column in reader.fieldnames}

            for row in reader:
                for column in reader.fieldnames:
                    value = parse_numeric(row.get(column))
                    if value is not None:
                        columns[column].append(value)

    except FileNotFoundError:
        print(f"Error: File '{filename}' was not found.")
        return
    except OSError as error:
        print(f"Error reading '{filename}': {error}")
        return

    for column, values in columns.items():
        if not values:
            continue

        print(f"Column: {column}")
        print(f"  Mean: {statistics.mean(values):.6f}")
        print(f"  Median: {statistics.median(values):.6f}")

        if len(values) > 1:
            print(f"  Standard Deviation: {statistics.stdev(values):.6f}")
        else:
            print("  Standard Deviation: N/A (requires at least two values)")

        print()


if __name__ == "__main__":
    main()