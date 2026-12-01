#!/usr/bin/env python3

import argparse
import sys
import pyDes


KEY = "DESCRYPT"


def encrypt_file(input_file, output_file):
    cipher = pyDes.des(
        KEY,
        pyDes.CBC,
        b"\0\0\0\0\0\0\0\0",
        padmode=pyDes.PAD_PKCS5,
    )

    with open(input_file, "rb") as infile:
        data = infile.read()

    encrypted_data = cipher.encrypt(data)

    with open(output_file, "wb") as outfile:
        outfile.write(encrypted_data)

    print(f"Encryption successful: {input_file} -> {output_file}")


def decrypt_file(input_file, output_file):
    cipher = pyDes.des(
        KEY,
        pyDes.CBC,
        b"\0\0\0\0\0\0\0\0",
        padmode=pyDes.PAD_PKCS5,
    )

    with open(input_file, "rb") as infile:
        encrypted_data = infile.read()

    decrypted_data = cipher.decrypt(encrypted_data)

    with open(output_file, "wb") as outfile:
        outfile.write(decrypted_data)

    print(f"Decryption successful: {input_file} -> {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Encrypt or decrypt files using DES."
    )
    parser.add_argument(
        "mode",
        choices=["encrypt", "decrypt"],
        help="Operation mode: encrypt or decrypt",
    )
    parser.add_argument(
        "input_file",
        help="Path to the input file",
    )
    parser.add_argument(
        "output_file",
        help="Path to the output file",
    )

    args = parser.parse_args()

    try:
        if args.mode == "encrypt":
            encrypt_file(args.input_file, args.output_file)
        else:
            decrypt_file(args.input_file, args.output_file)
    except FileNotFoundError as error:
        print(f"Error: File not found: {error.filename}", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print("Error: Permission denied.", file=sys.stderr)
        sys.exit(1)
    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()