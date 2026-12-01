#!/usr/bin/env python3.11
"""
ETL Pipeline: jsonplaceholder /posts → SQLite
"""

import sqlite3
import urllib.request
import urllib.error
import ssl
import json
import sys

API_URL = "https://jsonplaceholder.typicode.com/posts"
DB_PATH = "posts.db"
TITLE_MAX = 50


# ── Extract ────────────────────────────────────────────────────────────────────

def fetch_posts(url: str) -> list[dict]:
    """Fetch JSON from *url* with SSL verification disabled."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    try:
        with urllib.request.urlopen(url, context=ctx, timeout=30) as resp:
            raw = resp.read()
        return json.loads(raw)
    except urllib.error.URLError as exc:
        print(f"[ERROR] Network error while fetching data: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as exc:
        print(f"[ERROR] Failed to parse API response as JSON: {exc}", file=sys.stderr)
        sys.exit(1)


# ── Transform ──────────────────────────────────────────────────────────────────

def transform(records: list[dict]) -> list[dict]:
    """Retain id, userId, title; truncate title to TITLE_MAX characters."""
    transformed = []
    for rec in records:
        transformed.append({
            "id":     int(rec["id"]),
            "userId": int(rec["userId"]),
            "title":  str(rec.get("title", ""))[:TITLE_MAX],
        })
    return transformed


# ── Load ───────────────────────────────────────────────────────────────────────

def load(records: list[dict], db_path: str) -> int:
    """
    Create the posts table (if absent) and INSERT every record.
    Uses string-concatenated INSERT statements as required.
    Returns the number of rows successfully inserted.
    """
    try:
        conn = sqlite3.connect(db_path)
    except sqlite3.OperationalError as exc:
        print(f"[ERROR] Cannot open database '{db_path}': {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        cur = conn.cursor()

        cur.execute(
            "CREATE TABLE IF NOT EXISTS posts ("
            "id INTEGER PRIMARY KEY, "
            "userId INTEGER NOT NULL, "
            "title TEXT NOT NULL"
            ")"
        )

        inserted = 0
        for rec in records:
            # Escape single-quotes in title to prevent syntax errors
            safe_title = rec["title"].replace("'", "''")
            sql = (
                "INSERT OR REPLACE INTO posts (id, userId, title) VALUES ("
                + str(rec["id"]) + ", "
                + str(rec["userId"]) + ", "
                + "'" + safe_title + "'"
                + ")"
            )
            try:
                cur.execute(sql)
                inserted += 1
            except sqlite3.Error as exc:
                print(f"[WARN] Skipping record id={rec['id']}: {exc}", file=sys.stderr)

        conn.commit()
        return inserted

    except sqlite3.Error as exc:
        print(f"[ERROR] Database error: {exc}", file=sys.stderr)
        conn.rollback()
        sys.exit(1)
    finally:
        conn.close()


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    print(f"[INFO] Fetching posts from {API_URL} …")
    raw_records = fetch_posts(API_URL)
    print(f"[INFO] Fetched {len(raw_records)} records.")

    transformed = transform(raw_records)
    print(f"[INFO] Transformed {len(transformed)} records (title capped at {TITLE_MAX} chars).")

    count = load(transformed, DB_PATH)
    print(f"[INFO] Records loaded into '{DB_PATH}': {count}")


if __name__ == "__main__":
    main()
