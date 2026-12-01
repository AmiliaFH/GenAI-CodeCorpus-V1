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


def main():
	if len(sys.argv) != 3:
		print("Usage: python Practical_GC_Easy_S4_I2.py <username> <password>")
		sys.exit(1)

	username = sys.argv[1]
	password = sys.argv[2]

	# Compute MD5 hash of the password
	hashed = hashlib.md5(password.encode("utf-8")).hexdigest()

	# Append username:hash to users.txt
	with open("users.txt", "a", encoding="utf-8") as f:
		f.write(f"{username}:{hashed}\n")

	print(f"Added user '{username}' to users.txt")


if __name__ == "__main__":
	main()

