#!/usr/bin/env python3.11
"""Generate a random alphanumeric token."""

import argparse
import random
import string


def generate_token(length: int) -> str:
    alphabet = string.ascii_letters + string.digits  # a-z, A-Z, 0-9
    return "".join(random.choices(alphabet, k=length))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a random alphanumeric token.")
    parser.add_argument(
        "length",
        nargs="?",
        type=int,
        default=32,
        help="Token length (default: 32)",
    )
    args = parser.parse_args()

    if args.length <= 0:
        parser.error("Length must be a positive integer.")

    print(generate_token(args.length))


if __name__ == "__main__":
    main()
