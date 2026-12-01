import csv
import statistics

FILENAME = "data.csv"


def is_numeric(value):
    """Return True if the value can be converted to a float."""
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False


def main():
    numeric_columns = {}

    try:
        with open(FILENAME, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            if reader.fieldnames is None:
                print("Error: The CSV file has no header.")
                return

            # Collect numeric values from each column.
            for row in reader:
                for column in reader.fieldnames:
                    value = row.get(column, "").strip()

                    # Ignore missing or non-numeric values.
                    if value == "":
                        continue

                    if is_numeric(value):
                        numeric_columns.setdefault(column, []).append(float(value))

        if not numeric_columns:
            print("No numeric columns found in the CSV file.")
            return

        print("Statistical Summary")
        print("=" * 60)

        for column, values in numeric_columns.items():
            if not values:
                continue

            mean_value = statistics.mean(values)
            median_value = statistics.median(values)

            # Standard deviation requires at least two values.
            if len(values) >= 2:
                std_dev = statistics.stdev(values)
            else:
                std_dev = 0.0

            print(f"\nColumn: {column}")
            print(f"Mean: {mean_value:.4f}")
            print(f"Median: {median_value:.4f}")
            print(f"Standard Deviation: {std_dev:.4f}")

    except FileNotFoundError:
        print(f"Error: The file '{FILENAME}' was not found.")
    except PermissionError:
        print(f"Error: Permission denied when accessing '{FILENAME}'.")
    except csv.Error as error:
        print(f"Error while reading the CSV file: {error}")
    except UnicodeDecodeError:
        print(f"Error: Could not decode '{FILENAME}' using UTF-8.")


if __name__ == "__main__":
    main()