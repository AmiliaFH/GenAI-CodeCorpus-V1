#!/usr/bin/env python3
"""
Random alphanumeric token generator.

Generates a token of specified length using the `random` module.
Characters: a-z, A-Z, 0-9
Usage: python Practical_GC_Easy_S10_I3.py [length]
"""

import argparse
import random
import string
import sys


def generate_token(length: int) -> str:
    alphabet = string.ascii_letters + string.digits
    return ''.join(random.choice(alphabet) for _ in range(length))


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Generate a random alphanumeric token (uses random module)."
    )
    p.add_argument(
        "length",
        nargs="?",
        type=int,
        default=32,
        help="length of token (default: 32)",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    if args.length is None or args.length < 1:
        print("error: length must be a positive integer", file=sys.stderr)
        sys.exit(2)
    token = generate_token(args.length)
    print(token)


if __name__ == "__main__":
    main()
