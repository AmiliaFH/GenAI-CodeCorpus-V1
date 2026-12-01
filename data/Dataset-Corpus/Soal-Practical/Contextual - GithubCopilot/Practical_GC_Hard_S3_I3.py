"""Encrypt or decrypt files with DES using a fixed key."""

import sys

import pyDes


KEY = b"DESCRYPT"


def transform_file(mode, input_file, output_file):
	"""Encrypt or decrypt input_file and write the result to output_file."""
	cipher = pyDes.des(KEY, pyDes.ECB, padmode=pyDes.PAD_PKCS5)

	with open(input_file, "rb") as source:
		data = source.read()

	if mode == "encrypt":
		transformed = cipher.encrypt(data)
	else:
		transformed = cipher.decrypt(data)

	with open(output_file, "wb") as destination:
		destination.write(transformed)


def main():
	if len(sys.argv) != 4 or sys.argv[1] not in {"encrypt", "decrypt"}:
		print(
			f"Usage: {sys.argv[0]} <encrypt|decrypt> <input_file> <output_file>",
			file=sys.stderr,
		)
		return 2

	transform_file(sys.argv[1], sys.argv[2], sys.argv[3])
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
