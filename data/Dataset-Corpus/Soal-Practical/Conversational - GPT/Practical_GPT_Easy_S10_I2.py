import argparse
import random
import string


def generate_token(length: int) -> str:
    characters = string.ascii_letters + string.digits
    return "".join(random.choice(characters) for _ in range(length))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a random alphanumeric token."
    )
    parser.add_argument(
        "length",
        nargs="?",
        type=int,
        default=32,
        help="Token length (default: 32)",
    )

    args = parser.parse_args()

    if args.length < 1:
        parser.error("Token length must be at least 1.")

    token = generate_token(args.length)
    print(token)


if __name__ == "__main__":
    main()