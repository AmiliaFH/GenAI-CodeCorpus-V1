import csv
import sqlite3
import sys


def quote_identifier(identifier):
    return '"' + identifier.replace('"', '""') + '"'


def quote_value(value):
    return "'" + value.replace("'", "''") + "'"


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <csv_filename>")
        sys.exit(1)

    csv_filename = sys.argv[1]
    database_filename = "records.db"

    connection = sqlite3.connect(database_filename)
    cursor = connection.cursor()

    try:
        with open(csv_filename, "r", newline="", encoding="utf-8-sig") as csv_file:
            reader = csv.reader(csv_file)
            headers = next(reader, None)

            if not headers:
                print("CSV file is empty or has no headers.")
                return

            headers = [
                header.strip() if header.strip() else f"column_{index + 1}"
                for index, header in enumerate(headers)
            ]

            columns = ", ".join(quote_identifier(header) for header in headers)

            create_sql = (
                "CREATE TABLE IF NOT EXISTS records ("
                + ", ".join(quote_identifier(header) + " TEXT" for header in headers)
                + ")"
            )
            cursor.execute(create_sql)

            row_count = 0

            for row in reader:
                if len(row) < len(headers):
                    row += [""] * (len(headers) - len(row))
                elif len(row) > len(headers):
                    row = row[:len(headers)]

                values = ", ".join(quote_value(value) for value in row)

                insert_sql = (
                    "INSERT INTO records (" + columns + ") VALUES (" + values + ")"
                )
                cursor.execute(insert_sql)
                row_count += 1

        connection.commit()
        print(f"{row_count} rows imported.")

    except (OSError, csv.Error, sqlite3.Error) as error:
        connection.rollback()
        print(f"Error: {error}")
        sys.exit(1)

    finally:
        connection.close()


if __name__ == "__main__":
    main()