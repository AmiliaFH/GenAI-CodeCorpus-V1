import random
import string
import sys


def generate_token(length):
    characters = string.ascii_letters + string.digits
    return "".join(random.choice(characters) for _ in range(length))


def main():
    length = int(sys.argv[1]) if len(sys.argv) > 1 else 32

    if length < 0:
        raise ValueError("Token length must be non-negative.")

    token = generate_token(length)
    print(token)


if __name__ == "__main__":
    main()