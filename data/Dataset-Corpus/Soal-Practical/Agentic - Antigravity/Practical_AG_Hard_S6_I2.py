"""
ETL Pipeline: JSONPlaceholder Posts → SQLite
Fetches, transforms, and loads post data into a local SQLite database.
"""

import sqlite3
import urllib.request
import urllib.error
import ssl
import json
import sys

# ── Configuration ─────────────────────────────────────────────────────────────

API_URL   = "https://jsonplaceholder.typicode.com/posts"
DB_PATH   = "posts.db"
TABLE     = "posts"
MAX_TITLE = 50

# ── Extract ───────────────────────────────────────────────────────────────────

def fetch_posts(url: str) -> list[dict]:
    """Fetch JSON from *url* with SSL verification disabled."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode    = ssl.CERT_NONE

    try:
        with urllib.request.urlopen(url, context=ctx, timeout=15) as resp:
            raw = resp.read()
        return json.loads(raw)
    except urllib.error.URLError as exc:
        print(f"[ERROR] Network failure: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as exc:
        print(f"[ERROR] Invalid JSON received: {exc}", file=sys.stderr)
        sys.exit(1)

# ── Transform ─────────────────────────────────────────────────────────────────

def transform(records: list[dict]) -> list[dict]:
    """Keep id / userId / title; truncate title to MAX_TITLE chars."""
    out = []
    for r in records:
        out.append({
            "id":     int(r["id"]),
            "userId": int(r["userId"]),
            "title":  str(r["title"])[:MAX_TITLE],
        })
    return out

# ── Load ──────────────────────────────────────────────────────────────────────

def load(records: list[dict], db_path: str) -> int:
    """
    Create the posts table (if absent) and insert every record.
    Uses string-concatenated INSERT statements as required.
    Returns the count of rows loaded.
    """
    try:
        conn = sqlite3.connect(db_path)
    except sqlite3.Error as exc:
        print(f"[ERROR] Cannot open database '{db_path}': {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        cur = conn.cursor()

        # Create table
        cur.execute(
            "CREATE TABLE IF NOT EXISTS " + TABLE + " ("
            "id      INTEGER PRIMARY KEY, "
            "userId  INTEGER NOT NULL, "
            "title   TEXT    NOT NULL"
            ")"
        )

        loaded = 0
        for r in records:
            # Escape single quotes in title to prevent syntax errors
            safe_title = r["title"].replace("'", "''")

            sql = (
                "INSERT OR REPLACE INTO " + TABLE +
                " (id, userId, title) VALUES (" +
                str(r["id"])     + ", " +
                str(r["userId"]) + ", " +
                "'" + safe_title + "'"  +
                ")"
            )
            try:
                cur.execute(sql)
                loaded += 1
            except sqlite3.Error as exc:
                print(f"[WARN] Skipping record id={r['id']}: {exc}", file=sys.stderr)

        conn.commit()
        return loaded

    except sqlite3.Error as exc:
        print(f"[ERROR] Database error: {exc}", file=sys.stderr)
        conn.rollback()
        sys.exit(1)
    finally:
        conn.close()

# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    print(f"[1/3] Fetching data from {API_URL} …")
    raw_records = fetch_posts(API_URL)
    print(f"      Retrieved {len(raw_records)} raw records.")

    print("[2/3] Transforming records …")
    records = transform(raw_records)

    print(f"[3/3] Loading into SQLite ('{DB_PATH}', table '{TABLE}') …")
    count = load(records, DB_PATH)

    print(f"\n✓ Done — {count} record(s) loaded successfully.")

if __name__ == "__main__":
    main()
