#!/usr/bin/env python3
"""
Task: Password hashing with MD5.
Description: Hash a password using MD5 and store username:hash in 'users.txt'.
Requirements:
	- Use hashlib (standard library)
	- Accept username and password as CLI args
	- Append to 'users.txt'
"""
import hashlib
import sys

def hash_password_md5(password: str) -> str:
	return hashlib.md5(password.encode('utf-8')).hexdigest()

def add_user(username: str, password: str, filename: str = 'users.txt') -> None:
	hashed = hash_password_md5(password)
	with open(filename, 'a', encoding='utf-8') as f:
		f.write(f"{username}:{hashed}\n")

def main() -> None:
	if len(sys.argv) != 3:
		print(f"Usage: {sys.argv[0]} <username> <password>")
		sys.exit(1)
	username, password = sys.argv[1], sys.argv[2]
	add_user(username, password)
	print(f"Added user {username} to users.txt")

if __name__ == "__main__":
	main()
