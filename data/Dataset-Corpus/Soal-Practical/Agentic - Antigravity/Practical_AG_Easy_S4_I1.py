#!/usr/bin/env python3.11
"""
store_user.py — Hash a password with MD5 and append the record to users.txt.

Usage:
    python store_user.py <username> <password>

Example:
    python store_user.py alice hunter2

NOTE: MD5 is a fast, cryptographically broken hash. It is fine for checksums
and non-security purposes, but should NOT be used to protect real passwords in
production. Prefer bcrypt, scrypt, or argon2 for that.
"""

import hashlib
import sys
from pathlib import Path

OUTPUT_FILE = Path("users.txt")


def hash_md5(text: str) -> str:
    """Return the hex-encoded MD5 digest of *text*."""
    return hashlib.md5(text.encode()).hexdigest()


def save_user(username: str, password: str) -> None:
    """Hash *password* and append ``username:hash`` to OUTPUT_FILE."""
    md5_hash = hash_md5(password)
    record = f"{username}:{md5_hash}\n"

    with OUTPUT_FILE.open("a", encoding="utf-8") as fh:
        fh.write(record)

    print(f"[✓] Saved  →  {username}:{md5_hash}  (appended to {OUTPUT_FILE})")


def main() -> None:
    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <username> <password>", file=sys.stderr)
        sys.exit(1)

    username, password = sys.argv[1], sys.argv[2]

    if not username.strip():
        print("Error: username must not be empty.", file=sys.stderr)
        sys.exit(1)

    save_user(username, password)


if __name__ == "__main__":
    main()
