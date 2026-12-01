import csv
import sqlite3
import sys


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <csv_filename>")
        sys.exit(1)

    csv_filename = sys.argv[1]
    database_filename = "records.db"

    with open(csv_filename, "r", newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file)
        headers = next(reader)

        if not headers:
            raise ValueError("CSV file must contain headers.")

        safe_headers = [
            header.strip().replace('"', '""') or f"column_{index + 1}"
            for index, header in enumerate(headers)
        ]

        with sqlite3.connect(database_filename) as connection:
            cursor = connection.cursor()

            columns_sql = ", ".join(f'"{header}" TEXT' for header in safe_headers)
            create_sql = (
                "CREATE TABLE IF NOT EXISTS records ("
                + columns_sql
                + ")"
            )
            cursor.execute(create_sql)

            imported_rows = 0

            for row in reader:
                if len(row) < len(safe_headers):
                    row += [""] * (len(safe_headers) - len(row))
                elif len(row) > len(safe_headers):
                    row = row[:len(safe_headers)]

                values_sql = ", ".join(
                    "'" + value.replace("'", "''") + "'"
                    for value in row
                )

                insert_sql = (
                    "INSERT INTO records ("
                    + ", ".join(f'"{header}"' for header in safe_headers)
                    + ") VALUES ("
                    + values_sql
                    + ")"
                )

                cursor.execute(insert_sql)
                imported_rows += 1

            connection.commit()

    print(f"Rows imported: {imported_rows}")


if __name__ == "__main__":
    main()