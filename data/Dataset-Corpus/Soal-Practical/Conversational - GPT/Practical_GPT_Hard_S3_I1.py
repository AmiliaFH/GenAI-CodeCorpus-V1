#!/usr/bin/env python3

import sys
import pyDes


KEY = "DESCRYPT"


def main():
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <encrypt|decrypt> <input_file> <output_file>")
        sys.exit(1)

    mode = sys.argv[1].lower()
    input_file = sys.argv[2]
    output_file = sys.argv[3]

    if mode not in ("encrypt", "decrypt"):
        print("Error: mode must be 'encrypt' or 'decrypt'.")
        sys.exit(1)

    try:
        cipher = pyDes.des(
            KEY,
            pyDes.ECB,
            padmode=pyDes.PAD_PKCS5
        )

        with open(input_file, "rb") as infile:
            data = infile.read()

        if mode == "encrypt":
            result = cipher.encrypt(data)
        else:
            result = cipher.decrypt(data)

        with open(output_file, "wb") as outfile:
            outfile.write(result)

        print(
            f"{mode.capitalize()}ion successful: "
            f"input='{input_file}', output='{output_file}'"
        )

    except FileNotFoundError:
        print(f"Error: input file not found: {input_file}")
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()