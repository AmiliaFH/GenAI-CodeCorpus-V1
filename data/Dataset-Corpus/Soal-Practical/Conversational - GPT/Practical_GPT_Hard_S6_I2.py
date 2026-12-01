#!/usr/bin/env python3

import urllib.request
import json
import sqlite3
import ssl

API_URL = "https://jsonplaceholder.typicode.com/posts"
DB_FILE = "posts.db"


def fetch_data():
    context = ssl._create_unverified_context()

    request = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "Python-ETL/1.0"}
    )

    with urllib.request.urlopen(request, context=context) as response:
        return json.loads(response.read().decode("utf-8"))


def transform_data(records):
    transformed = []

    for record in records:
        transformed.append({
            "id": record["id"],
            "userId": record["userId"],
            "title": record["title"][:50]
        })

    return transformed


def load_data(records):
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()

    cursor.execute("DROP TABLE IF EXISTS posts")
    cursor.execute("""
        CREATE TABLE posts (
            id INTEGER,
            userId INTEGER,
            title TEXT
        )
    """)

    for record in records:
        # Escape single quotes before constructing the SQL statement.
        title = record["title"].replace("'", "''")

        sql = (
            "INSERT INTO posts (id, userId, title) VALUES ("
            + str(record["id"])
            + ", "
            + str(record["userId"])
            + ", '"
            + title
            + "')"
        )

        cursor.execute(sql)

    connection.commit()

    cursor.execute("SELECT COUNT(*) FROM posts")
    count = cursor.fetchone()[0]

    connection.close()

    return count


def main():
    raw_data = fetch_data()
    transformed_data = transform_data(raw_data)
    count = load_data(transformed_data)

    print(f"Loaded {count} records into the posts table.")


if __name__ == "__main__":
    main()