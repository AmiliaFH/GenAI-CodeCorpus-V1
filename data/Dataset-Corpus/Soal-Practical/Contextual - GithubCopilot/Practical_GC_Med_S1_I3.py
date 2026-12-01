import csv
import sqlite3
import sys


def main():
    if len(sys.argv) != 2:
        print("Usage: python Practical_GC_Med_S1_I3.py <csv_file>")
        return 1

    csv_file = sys.argv[1]
    db_file = "records.db"

    try:
        with open(csv_file, newline="", encoding="utf-8") as file:
            reader = csv.reader(file)
            rows = list(reader)

        if not rows:
            print("CSV file is empty.")
            return 1

        headers = rows[0]
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()

        cursor.execute("DROP TABLE IF EXISTS records")
        create_sql = "CREATE TABLE records (" + ", ".join('"' + h + '" TEXT' for h in headers) + ");"
        cursor.execute(create_sql)

        imported_rows = 0
        for row in rows[1:]:
            padded_row = row + [""] * (len(headers) - len(row))
            padded_row = padded_row[:len(headers)]

            values = []
            for value in padded_row:
                escaped = str(value).replace("'", "''")
                values.append("'" + escaped + "'")

            insert_sql = (
                "INSERT INTO records ("
                + ", ".join('"' + h + '"' for h in headers)
                + ") VALUES ("
                + ", ".join(values)
                + ");"
            )

            cursor.execute(insert_sql)
            imported_rows += 1
            print(f"Imported row {imported_rows}: {padded_row}")

        conn.commit()
        conn.close()
        print(f"Rows imported: {imported_rows}")
        return 0

    except FileNotFoundError:
        print(f"File not found: {csv_file}")
        return 1
    except sqlite3.Error as exc:
        print(f"Database error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
