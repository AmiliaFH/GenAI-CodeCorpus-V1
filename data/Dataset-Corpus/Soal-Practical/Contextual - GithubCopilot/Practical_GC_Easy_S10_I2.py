#!/usr/bin/env python3
"""
Random alphanumeric token generator.

Usage: python3 Practical_GC_Easy_S10_I2.py [length]

Defaults to length=32. Uses the `random` module as requested.
"""

import random
import string
import sys


def generate_token(length: int) -> str:
	chars = string.ascii_letters + string.digits
	return ''.join(random.choice(chars) for _ in range(length))


def parse_length(argv) -> int:
	if len(argv) <= 1:
		return 32
	try:
		n = int(argv[1])
	except ValueError:
		print(f"Invalid length: {argv[1]!r}", file=sys.stderr)
		sys.exit(2)
	if n < 1:
		print("Length must be >= 1", file=sys.stderr)
		sys.exit(2)
	return n


def main() -> None:
	length = parse_length(sys.argv)
	print(generate_token(length))


if __name__ == "__main__":
	main()
