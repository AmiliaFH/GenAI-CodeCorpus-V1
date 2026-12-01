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
        headers={"User-Agent": "Python ETL Client"}
    )

    with urllib.request.urlopen(request, context=context) as response:
        return json.loads(response.read().decode("utf-8"))


def transform_data(data):
    transformed = []

    for item in data:
        transformed.append({
            "id": item["id"],
            "userId": item["userId"],
            "title": item["title"][:50]
        })

    return transformed


def load_data(data):
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY,
            userId INTEGER NOT NULL,
            title TEXT NOT NULL
        )
    """)

    cursor.execute("DELETE FROM posts")

    for item in data:
        title = item["title"].replace("'", "''")

        sql = (
            "INSERT INTO posts (id, userId, title) VALUES ("
            + str(item["id"])
            + ", "
            + str(item["userId"])
            + ", '"
            + title
            + "')"
        )

        cursor.execute(sql)

    connection.commit()

    count = cursor.execute("SELECT COUNT(*) FROM posts").fetchone()[0]

    connection.close()

    return count


def main():
    raw_data = fetch_data()
    transformed_data = transform_data(raw_data)
    loaded_count = load_data(transformed_data)

    print(f"Records loaded: {loaded_count}")


if __name__ == "__main__":
    main()