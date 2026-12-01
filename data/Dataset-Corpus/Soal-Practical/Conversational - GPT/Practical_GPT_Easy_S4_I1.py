#!/usr/bin/env python3

import sys
import hashlib


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <username> <password>")
        sys.exit(1)

    username = sys.argv[1]
    password = sys.argv[2]

    password_hash = hashlib.md5(password.encode("utf-8")).hexdigest()

    with open("users.txt", "a", encoding="utf-8") as file:
        file.write(f"{username}:{password_hash}\n")

    print(f"User '{username}' saved successfully.")


if __name__ == "__main__":
    main()