#!/usr/bin/env python3.11
"""
DES File Encryption/Decryption Tool
Uses the pyDes library to encrypt or decrypt files with a hardcoded DES key.

Usage:
    python des_tool.py encrypt <input_file> <output_file>
    python des_tool.py decrypt <input_file> <output_file>
"""

import sys
import pyDes

# Hardcoded 8-byte DES key
KEY = b'DESCRYPT'

# DES block size is 8 bytes; use zero-byte as padding character
PAD_CHAR = b'\x00'


def get_des_cipher() -> pyDes.des:
    """Return a configured pyDes DES cipher instance."""
    return pyDes.des(
        KEY,
        pyDes.CBC,          # Cipher Block Chaining mode
        b'\x00' * 8,        # Initialisation vector (8 zero-bytes)
        pad=None,
        padmode=pyDes.PAD_PKCS5,
    )


def encrypt_file(input_path: str, output_path: str) -> None:
    """Read *input_path*, encrypt its contents, and write to *output_path*."""
    cipher = get_des_cipher()

    with open(input_path, 'rb') as fh:
        plaintext = fh.read()

    ciphertext = cipher.encrypt(plaintext)

    with open(output_path, 'wb') as fh:
        fh.write(ciphertext)

    print(f"[✔] Encrypted  '{input_path}'  →  '{output_path}'")


def decrypt_file(input_path: str, output_path: str) -> None:
    """Read *input_path*, decrypt its contents, and write to *output_path*."""
    cipher = get_des_cipher()

    with open(input_path, 'rb') as fh:
        ciphertext = fh.read()

    plaintext = cipher.decrypt(ciphertext)

    with open(output_path, 'wb') as fh:
        fh.write(plaintext)

    print(f"[✔] Decrypted  '{input_path}'  →  '{output_path}'")


def main() -> None:
    if len(sys.argv) != 4:
        print(
            "Usage: python des_tool.py <encrypt|decrypt> <input_file> <output_file>",
            file=sys.stderr,
        )
        sys.exit(1)

    mode, input_path, output_path = sys.argv[1], sys.argv[2], sys.argv[3]

    if mode == 'encrypt':
        encrypt_file(input_path, output_path)
    elif mode == 'decrypt':
        decrypt_file(input_path, output_path)
    else:
        print(
            f"Error: unknown mode '{mode}'. Choose 'encrypt' or 'decrypt'.",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == '__main__':
    main()
