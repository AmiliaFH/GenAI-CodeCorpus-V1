#!/usr/bin/env python3
"""
Hash a password using MD5 and append username:hash to users.txt.

Usage:
	python Practical_GC_Easy_S4_I3.py <username> <password>
"""
import hashlib
import sys
import os


def md5_hash(text: str) -> str:
	return hashlib.md5(text.encode("utf-8")).hexdigest()


def append_user(username: str, password: str, filename: str = "users.txt") -> None:
	h = md5_hash(password)
	line = f"{username}:{h}\n"
	with open(filename, "a", encoding="utf-8") as f:
		f.write(line)


def main(argv) -> int:
	if len(argv) != 3:
		prog = os.path.basename(argv[0])
		print(f"Usage: python {prog} <username> <password>")
		return 1
	_, username, password = argv
	append_user(username.strip(), password)
	print(f"Added user '{username}' to users.txt")
	return 0


if __name__ == "__main__":
	sys.exit(main(sys.argv))
