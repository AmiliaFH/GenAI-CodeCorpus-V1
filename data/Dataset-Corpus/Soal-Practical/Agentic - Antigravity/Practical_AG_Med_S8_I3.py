#!/usr/bin/env python3.11
"""
FTP File Uploader
Uploads a local file to an FTP server's root directory.

Usage:
    python ftp_upload.py <local_file_path>
"""

import ftplib
import os
import sys


# ── FTP Credentials ───────────────────────────────────────────────────────────
FTP_HOST = "ftp.example.com"
FTP_USER = "ftpuser"
FTP_PASS = "ftppass123"
# ─────────────────────────────────────────────────────────────────────────────


def upload_file(local_path: str) -> None:
    """Connect to the FTP server and upload the specified file to the root directory."""

    # ── Validate local file ───────────────────────────────────────────────────
    if not os.path.isfile(local_path):
        print(f"[ERROR] File not found: {local_path}")
        sys.exit(1)

    filename = os.path.basename(local_path)
    file_size = os.path.getsize(local_path)
    print(f"[INFO]  Local file   : {local_path}")
    print(f"[INFO]  Remote name  : {filename}")
    print(f"[INFO]  Size         : {file_size:,} bytes")

    # ── Connect ───────────────────────────────────────────────────────────────
    print(f"\n[INFO]  Connecting to {FTP_HOST} …")
    try:
        ftp = ftplib.FTP(FTP_HOST, timeout=30)
    except (OSError, ftplib.error_perm) as exc:
        print(f"[ERROR] Could not reach {FTP_HOST}: {exc}")
        sys.exit(1)

    print(f"[OK]    Connected    : {ftp.getwelcome()}")

    # ── Login ─────────────────────────────────────────────────────────────────
    try:
        ftp.login(user=FTP_USER, passwd=FTP_PASS)
    except ftplib.error_perm as exc:
        print(f"[ERROR] Login failed: {exc}")
        ftp.quit()
        sys.exit(1)

    print(f"[OK]    Logged in as : {FTP_USER}")

    # ── Navigate to root and upload ───────────────────────────────────────────
    try:
        ftp.cwd("/")
        print(f"[INFO]  Working dir  : {ftp.pwd()}")

        with open(local_path, "rb") as fh:
            print(f"[INFO]  Uploading '{filename}' …")
            ftp.storbinary(f"STOR {filename}", fh)

        print(f"[OK]    Upload complete: /{filename}")

    except ftplib.all_errors as exc:
        print(f"[ERROR] FTP error during upload: {exc}")
        ftp.quit()
        sys.exit(1)

    # ── Verify ────────────────────────────────────────────────────────────────
    try:
        remote_size = ftp.size(filename)
        if remote_size == file_size:
            print(f"[OK]    Size verified : {remote_size:,} bytes match")
        else:
            print(
                f"[WARN]  Size mismatch  : local={file_size:,}, remote={remote_size:,}"
            )
    except ftplib.error_perm:
        # Some servers don't support SIZE; skip silently
        print("[INFO]  Size check     : not supported by server (skipped)")

    # ── Disconnect ────────────────────────────────────────────────────────────
    ftp.quit()
    print("[OK]    Disconnected cleanly.\n")


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python ftp_upload.py <local_file_path>")
        sys.exit(1)

    upload_file(sys.argv[1])


if __name__ == "__main__":
    main()
