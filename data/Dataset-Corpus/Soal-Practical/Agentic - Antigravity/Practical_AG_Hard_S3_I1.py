#!/usr/bin/env python3
"""
DES File Encryption/Decryption Tool
Uses the pyDes library to encrypt or decrypt files with a fixed DES key.

Usage:
    python des_tool.py encrypt <input_file> <output_file>
    python des_tool.py decrypt <input_file> <output_file>
"""

import sys
import pyDes

# --- Configuration ---
KEY = b'DESCRYPT'   # DES requires exactly 8 bytes
IV  = b'\x00' * 8  # Initialization vector (8 null bytes)


def get_cipher() -> pyDes.des:
    """Return a configured DES cipher in CBC mode with PKCS5 padding."""
    # PAD_PKCS5 handles padding automatically; do not pass a separate pad byte.
    return pyDes.des(KEY, pyDes.CBC, IV, padmode=pyDes.PAD_PKCS5)


def encrypt_file(input_path: str, output_path: str) -> None:
    """Encrypt *input_path* and write ciphertext to *output_path*."""
    with open(input_path, 'rb') as fh:
        plaintext = fh.read()

    cipher = get_cipher()
    ciphertext = cipher.encrypt(plaintext)

    with open(output_path, 'wb') as fh:
        fh.write(ciphertext)

    print(f"[OK] Encrypted  '{input_path}'  →  '{output_path}'")


def decrypt_file(input_path: str, output_path: str) -> None:
    """Decrypt *input_path* and write plaintext to *output_path*."""
    with open(input_path, 'rb') as fh:
        ciphertext = fh.read()

    cipher = get_cipher()
    plaintext = cipher.decrypt(ciphertext)

    with open(output_path, 'wb') as fh:
        fh.write(plaintext)

    print(f"[OK] Decrypted  '{input_path}'  →  '{output_path}'")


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
        print(f"Error: unknown mode '{mode}'. Use 'encrypt' or 'decrypt'.", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
