"""
ETL Pipeline: jsonplaceholder /posts -> SQLite
Python 3.11
"""

import json
import sqlite3
import urllib.request
import urllib.error
import ssl
import sys


API_URL = "https://jsonplaceholder.typicode.com/posts"
DB_PATH = "posts.db"
TITLE_MAX_LEN = 50


# ── Extract ────────────────────────────────────────────────────────────────────

def fetch_posts(url: str) -> list[dict]:
    """Fetch JSON array from *url* with SSL verification disabled."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    try:
        with urllib.request.urlopen(url, context=ctx, timeout=30) as resp:
            raw = resp.read()
    except urllib.error.URLError as exc:
        print(f"[ERROR] Network failure: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except TimeoutError:
        print("[ERROR] Request timed out.", file=sys.stderr)
        sys.exit(1)

    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"[ERROR] Invalid JSON from API: {exc}", file=sys.stderr)
        sys.exit(1)


# ── Transform ──────────────────────────────────────────────────────────────────

def transform(records: list[dict]) -> list[dict]:
    """Retain id, userId, title; truncate title to TITLE_MAX_LEN chars."""
    transformed = []
    for rec in records:
        transformed.append({
            "id":     int(rec["id"]),
            "userId": int(rec["userId"]),
            "title":  str(rec["title"])[:TITLE_MAX_LEN],
        })
    return transformed


# ── Load ───────────────────────────────────────────────────────────────────────

def load(records: list[dict], db_path: str) -> int:
    """
    Create the posts table (if needed) and INSERT all records.
    Returns the count of rows inserted.
    Uses string-concatenated INSERT statements as required.
    """
    try:
        conn = sqlite3.connect(db_path)
    except sqlite3.OperationalError as exc:
        print(f"[ERROR] Cannot open database '{db_path}': {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        with conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS posts ("
                "  id      INTEGER PRIMARY KEY,"
                "  userId  INTEGER NOT NULL,"
                "  title   TEXT    NOT NULL"
                ");"
            )

            inserted = 0
            for rec in records:
                # Escape single quotes to prevent SQL injection within the
                # string-concatenation approach required by the spec.
                title_safe = rec["title"].replace("'", "''")
                sql = (
                    "INSERT OR REPLACE INTO posts (id, userId, title) VALUES ("
                    + str(rec["id"]) + ", "
                    + str(rec["userId"]) + ", "
                    + "'" + title_safe + "'"
                    + ");"
                )
                conn.execute(sql)
                inserted += 1

    except sqlite3.DatabaseError as exc:
        print(f"[ERROR] Database error during load: {exc}", file=sys.stderr)
        conn.close()
        sys.exit(1)
    finally:
        conn.close()

    return inserted


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    print(f"[1/3] Fetching data from {API_URL} …")
    raw_records = fetch_posts(API_URL)
    print(f"      {len(raw_records)} records received.")

    print("[2/3] Transforming records …")
    clean_records = transform(raw_records)

    print(f"[3/3] Loading into SQLite '{DB_PATH}' …")
    count = load(clean_records, DB_PATH)

    print(f"\n✓ Records loaded: {count}")


if __name__ == "__main__":
    main()
