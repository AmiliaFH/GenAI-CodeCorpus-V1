import random
import string
import sys


def generate_token(length: int) -> str:
    characters = string.ascii_letters + string.digits
    return "".join(random.choice(characters) for _ in range(length))


def main() -> None:
    try:
        length = int(sys.argv[1]) if len(sys.argv) > 1 else 32
        if length < 1:
            raise ValueError("Token length must be a positive integer.")
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    token = generate_token(length)
    print(token)


if __name__ == "__main__":
    main()