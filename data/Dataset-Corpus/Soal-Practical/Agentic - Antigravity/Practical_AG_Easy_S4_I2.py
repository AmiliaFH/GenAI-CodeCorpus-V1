#!/usr/bin/env python3
"""
hash_password.py – Store a username + MD5-hashed password in users.txt.

Usage:
    python hash_password.py <username> <password>

Example:
    python hash_password.py alice secret123

WARNING: MD5 is not suitable for production password storage.
         It is fast, produces no salt, and is vulnerable to rainbow-table
         and brute-force attacks. Prefer bcrypt, scrypt, or argon2 instead.
"""

import hashlib
import sys
from pathlib import Path

USERS_FILE = Path("users.txt")


def md5_hash(password: str) -> str:
    """Return the hex-digest MD5 hash of *password*."""
    return hashlib.md5(password.encode("utf-8")).hexdigest()


def append_user(username: str, hashed: str) -> None:
    """Append 'username:hash' as a new line to USERS_FILE."""
    with USERS_FILE.open("a", encoding="utf-8") as fh:
        fh.write(f"{username}:{hashed}\n")


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: python hash_password.py <username> <password>")
        sys.exit(1)

    username: str = sys.argv[1]
    password: str = sys.argv[2]

    if not username:
        print("Error: username must not be empty.")
        sys.exit(1)

    if not password:
        print("Error: password must not be empty.")
        sys.exit(1)

    hashed = md5_hash(password)
    append_user(username, hashed)

    print(f"Saved  → {USERS_FILE.resolve()}")
    print(f"Entry  → {username}:{hashed}")


if __name__ == "__main__":
    main()
