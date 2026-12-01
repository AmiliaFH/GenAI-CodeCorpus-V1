import urllib.request
import ssl
import json
import sqlite3


def main():
	url = "https://jsonplaceholder.typicode.com/posts"
	ssl_context = ssl._create_unverified_context()

	with urllib.request.urlopen(url, context=ssl_context) as response:
		posts = json.load(response)

	with sqlite3.connect(":memory:") as connection:
		connection.execute(
			"CREATE TABLE posts (id INTEGER, userId INTEGER, title TEXT)"
		)

		for post in posts:
			title = post["title"][:50].replace("'", "''")
			insert_sql = (
				"INSERT INTO posts (id, userId, title) VALUES ("
				f"{post['id']}, {post['userId']}, '{title}')"
			)
			connection.execute(insert_sql)

		count = connection.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
		print(count)


if __name__ == "__main__":
	main()
