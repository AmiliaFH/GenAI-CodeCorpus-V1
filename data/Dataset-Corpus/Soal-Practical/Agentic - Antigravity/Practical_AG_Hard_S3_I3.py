#!/usr/bin/env python3
"""
DES File Encryption/Decryption Tool
Uses pyDes library with a hardcoded 8-byte key.

Usage:
    python des_crypt.py encrypt <input_file> <output_file>
    python des_crypt.py decrypt <input_file> <output_file>
"""

import sys
import pyDes

KEY = b'DESCRYPT'  # 8-byte DES key
PAD_CHAR = b'\x00'  # Null-byte padding


def get_cipher() -> pyDes.des:
    """Return a configured DES cipher instance (CBC mode with null IV)."""
    return pyDes.des(
        KEY,
        pyDes.CBC,
        IV=b'\x00' * 8,
        pad=PAD_CHAR[0],
        padmode=pyDes.PAD_PKCS5,
    )


def encrypt_file(input_path: str, output_path: str) -> None:
    with open(input_path, 'rb') as f:
        plaintext = f.read()

    ciphertext = get_cipher().encrypt(plaintext)

    with open(output_path, 'wb') as f:
        f.write(ciphertext)

    print(f"[✓] Encrypted  '{input_path}'  →  '{output_path}'")


def decrypt_file(input_path: str, output_path: str) -> None:
    with open(input_path, 'rb') as f:
        ciphertext = f.read()

    plaintext = get_cipher().decrypt(ciphertext)

    with open(output_path, 'wb') as f:
        f.write(plaintext)

    print(f"[✓] Decrypted  '{input_path}'  →  '{output_path}'")


def main() -> None:
    if len(sys.argv) != 4:
        print("Usage: python des_crypt.py <encrypt|decrypt> <input_file> <output_file>")
        sys.exit(1)

    mode, input_path, output_path = sys.argv[1], sys.argv[2], sys.argv[3]

    if mode == 'encrypt':
        encrypt_file(input_path, output_path)
    elif mode == 'decrypt':
        decrypt_file(input_path, output_path)
    else:
        print(f"[✗] Unknown mode '{mode}'. Use 'encrypt' or 'decrypt'.")
        sys.exit(1)


if __name__ == '__main__':
    main()
