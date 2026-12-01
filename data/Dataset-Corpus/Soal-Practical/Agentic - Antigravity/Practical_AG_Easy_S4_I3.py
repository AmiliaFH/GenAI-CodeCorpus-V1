#!/usr/bin/env python3.11
"""
hash_password.py – Store username:md5hash pairs in users.txt.

Usage:
    python hash_password.py <username> <password>
"""

import hashlib
import sys


def md5_hash(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()


def save_user(username: str, password: str, filepath: str = "users.txt") -> None:
    hashed = md5_hash(password)
    with open(filepath, "a") as f:
        f.write(f"{username}:{hashed}\n")
    print(f"[✓] Saved  →  {username}:{hashed}  (in '{filepath}')")


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: python hash_password.py <username> <password>")
        sys.exit(1)

    username, password = sys.argv[1], sys.argv[2]
    save_user(username, password)


if __name__ == "__main__":
    main()
