import csv
import sqlite3
import sys


def quote_identifier(identifier):
    return '"' + identifier.replace('"', '""') + '"'


def quote_value(value):
    return "'" + value.replace("'", "''") + "'"


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <csv_filename>")
        sys.exit(1)

    csv_filename = sys.argv[1]
    database_filename = "records.db"

    with open(csv_filename, "r", newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file)

        try:
            headers = next(reader)
        except StopIteration:
            print("CSV file is empty.")
            sys.exit(1)

        if not headers or any(not header.strip() for header in headers):
            print("CSV headers must not be empty.")
            sys.exit(1)

        column_names = [quote_identifier(header) for header in headers]

        conn = sqlite3.connect(database_filename)

        try:
            create_sql = (
                "CREATE TABLE IF NOT EXISTS records ("
                + ", ".join(column + " TEXT" for column in column_names)
                + ")"
            )
            conn.execute(create_sql)

            row_count = 0

            for row in reader:
                if len(row) != len(headers):
                    raise ValueError(
                        f"Row {row_count + 2} has {len(row)} columns; "
                        f"expected {len(headers)}."
                    )

                values = [quote_value(value) for value in row]

                insert_sql = (
                    "INSERT INTO records ("
                    + ", ".join(column_names)
                    + ") VALUES ("
                    + ", ".join(values)
                    + ")"
                )

                conn.execute(insert_sql)
                row_count += 1

            conn.commit()
            print(f"{row_count} rows imported.")

        finally:
            conn.close()


if __name__ == "__main__":
    main()