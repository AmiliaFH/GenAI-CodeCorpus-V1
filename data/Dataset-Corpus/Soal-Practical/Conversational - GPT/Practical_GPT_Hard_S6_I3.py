import urllib.request
import json
import sqlite3
import ssl

API_URL = "https://jsonplaceholder.typicode.com/posts"
DB_FILE = "posts.db"

def fetch_data():
    context = ssl._create_unverified_context()
    with urllib.request.urlopen(API_URL, context=context) as response:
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
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS posts")
    cursor.execute("""
        CREATE TABLE posts (
            id INTEGER,
            userId INTEGER,
            title TEXT
        )
    """)

    for item in data:
        title = item["title"].replace("'", "''")
        sql = (
            "INSERT INTO posts (id, userId, title) VALUES ("
            + str(item["id"]) + ", "
            + str(item["userId"]) + ", '"
            + title + "')"
        )
        cursor.execute(sql)

    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM posts")
    count = cursor.fetchone()[0]

    conn.close()
    return count

def main():
    raw_data = fetch_data()
    transformed_data = transform_data(raw_data)
    count = load_data(transformed_data)
    print(f"Records loaded: {count}")

if __name__ == "__main__":
    main()