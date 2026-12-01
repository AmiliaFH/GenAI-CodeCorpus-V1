import csv
import statistics


def is_numeric(value):
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False


def main():
    filename = "data.csv"

    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            print("The CSV file has no headers.")
            return

        columns = {name: [] for name in reader.fieldnames}

        for row in reader:
            for column in reader.fieldnames:
                value = row[column]

                if value is None or value.strip() == "":
                    continue

                if is_numeric(value):
                    columns[column].append(float(value))

        for column, values in columns.items():
            if values:
                mean_value = statistics.mean(values)
                median_value = statistics.median(values)
                std_dev = statistics.stdev(values) if len(values) > 1 else 0.0

                print(f"Column: {column}")
                print(f"Mean: {mean_value}")
                print(f"Median: {median_value}")
                print(f"Standard Deviation: {std_dev}")
                print()


if __name__ == "__main__":
    main()