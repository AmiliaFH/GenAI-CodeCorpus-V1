#!/usr/bin/env python3.11
"""
FTP File Uploader
Uploads a local file to an FTP server's root directory.

Usage:
    python ftp_upload.py <local_file_path>
"""

import sys
import os
from ftplib import FTP, all_errors

# ── Hardcoded FTP credentials ──────────────────────────────────────────────────
FTP_HOST = "ftp.example.com"
FTP_USER = "ftpuser"
FTP_PASS = "ftppass123"
# ──────────────────────────────────────────────────────────────────────────────


def upload_file(local_path: str) -> None:
    """Connect to the FTP server and upload the given file to the root directory."""

    # ── Validate the local file ────────────────────────────────────────────────
    if not os.path.isfile(local_path):
        print(f"[ERROR] File not found: {local_path}")
        sys.exit(1)

    filename = os.path.basename(local_path)
    file_size = os.path.getsize(local_path)
    print(f"[INFO]  Local file  : {local_path} ({file_size:,} bytes)")

    # ── Connect ────────────────────────────────────────────────────────────────
    print(f"[INFO]  Connecting to {FTP_HOST} as '{FTP_USER}' …")
    try:
        ftp = FTP()
        ftp.connect(host=FTP_HOST, port=21, timeout=30)
        welcome = ftp.getwelcome()
        print(f"[OK]    Connected   : {welcome}")

        ftp.login(user=FTP_USER, passwd=FTP_PASS)
        print(f"[OK]    Logged in as: {FTP_USER}")

        # ── Navigate to root and upload ────────────────────────────────────────
        ftp.cwd("/")
        print(f"[INFO]  Working dir : {ftp.pwd()}")

        with open(local_path, "rb") as fh:
            print(f"[INFO]  Uploading   : {filename} …")
            ftp.storbinary(f"STOR {filename}", fh)

        print(f"[OK]    Upload complete: '{filename}' → {FTP_HOST}/")

        # ── Confirm the file is visible on the server ──────────────────────────
        remote_files = ftp.nlst()
        if filename in remote_files:
            print(f"[OK]    Verified    : '{filename}' is present on the server.")
        else:
            print(f"[WARN]  '{filename}' not found in directory listing (may still be OK).")

        ftp.quit()
        print("[OK]    Connection closed.")

    except all_errors as exc:
        print(f"[ERROR] FTP error: {exc}")
        sys.exit(1)


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python ftp_upload.py <local_file_path>")
        sys.exit(1)

    upload_file(sys.argv[1])


if __name__ == "__main__":
    main()
