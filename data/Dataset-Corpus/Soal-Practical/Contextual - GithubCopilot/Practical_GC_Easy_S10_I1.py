"""
Task: Random alphanumeric token generator.
Description: Generate a random alphanumeric token of specified length using the random module.
Requirements:
    - Use random module (not secrets)
    - Accept length as CLI arg (default 32)
    - Characters: a-z, A-Z, 0-9
"""
import random
import string
import sys


def generate_token(length: int = 32) -> str:
    alphabet = string.ascii_letters + string.digits
    return ''.join(random.choices(alphabet, k=length))


def parse_length(argv) -> int:
    if len(argv) < 2:
        return 32
    try:
        n = int(argv[1])
    except ValueError:
        print(f"Invalid length '{argv[1]}', using default 32.", file=sys.stderr)
        return 32
    if n < 1:
        print("Length must be a positive integer, using default 32.", file=sys.stderr)
        return 32
    return n


def main() -> None:
    length = parse_length(sys.argv)
    print(generate_token(length))


if __name__ == "__main__":
    main()
