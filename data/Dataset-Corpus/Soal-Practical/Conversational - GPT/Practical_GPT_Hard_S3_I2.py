#!/usr/bin/env python3

import sys
import pyDes


KEY = "DESCRYPT"


def encrypt_file(input_file, output_file):
    cipher = pyDes.des(
        KEY,
        pyDes.ECB,
        padmode=pyDes.PAD_PKCS5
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
        pyDes.ECB,
        padmode=pyDes.PAD_PKCS5
    )

    with open(input_file, "rb") as infile:
        data = infile.read()

    decrypted_data = cipher.decrypt(data)

    with open(output_file, "wb") as outfile:
        outfile.write(decrypted_data)

    print(f"Decryption successful: {input_file} -> {output_file}")


def main():
    if len(sys.argv) != 4:
        print(
            "Usage: python des_file.py "
            "<encrypt|decrypt> <input_file> <output_file>"
        )
        sys.exit(1)

    mode = sys.argv[1].lower()
    input_file = sys.argv[2]
    output_file = sys.argv[3]

    try:
        if mode == "encrypt":
            encrypt_file(input_file, output_file)
        elif mode == "decrypt":
            decrypt_file(input_file, output_file)
        else:
            print("Error: mode must be 'encrypt' or 'decrypt'.")
            sys.exit(1)
    except FileNotFoundError as error:
        print(f"Error: file not found: {error.filename}")
        sys.exit(1)
    except Exception as error:
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()