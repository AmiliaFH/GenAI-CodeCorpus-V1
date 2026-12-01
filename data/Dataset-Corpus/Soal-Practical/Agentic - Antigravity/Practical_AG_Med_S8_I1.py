#!/usr/bin/env python3.11
"""
FTP File Uploader
Uploads a local file to the root directory of an FTP server.

Usage:
    python ftp_upload.py <local_file_path>
"""

import sys
import os
from ftplib import FTP, error_perm, error_temp, all_errors

# --- Hardcoded FTP Credentials ---
FTP_HOST = "ftp.example.com"
FTP_USER = "ftpuser"
FTP_PASSWORD = "ftppass123"


def upload_file(local_path: str) -> None:
    """Connect to the FTP server and upload a file to the root directory."""

    # Validate local file
    if not os.path.exists(local_path):
        print(f"[ERROR] File not found: {local_path}")
        sys.exit(1)

    if not os.path.isfile(local_path):
        print(f"[ERROR] Path is not a file: {local_path}")
        sys.exit(1)

    filename = os.path.basename(local_path)
    file_size = os.path.getsize(local_path)

    print(f"[INFO]  Local file   : {local_path}")
    print(f"[INFO]  File name    : {filename}")
    print(f"[INFO]  File size    : {file_size:,} bytes")
    print(f"[INFO]  Target host  : {FTP_HOST}")
    print("-" * 50)

    try:
        # Connect to server
        print(f"[INFO]  Connecting to {FTP_HOST} ...")
        ftp = FTP()
        ftp.connect(host=FTP_HOST, port=21, timeout=30)
        print(f"[OK]    Connected    : {ftp.getwelcome()}")

        # Authenticate
        print(f"[INFO]  Logging in as '{FTP_USER}' ...")
        ftp.login(user=FTP_USER, passwd=FTP_PASSWORD)
        print(f"[OK]    Authenticated as '{FTP_USER}'")

        # Confirm root directory
        current_dir = ftp.pwd()
        print(f"[INFO]  Working dir  : {current_dir}")

        # Upload file in binary mode
        remote_path = f"/{filename}"
        print(f"[INFO]  Uploading to : {remote_path} ...")

        with open(local_path, "rb") as f:
            ftp.storbinary(f"STOR {filename}", f)

        print(f"[OK]    Upload complete: '{filename}' -> '{remote_path}'")

        # Verify upload by listing the file
        listed = ftp.nlst()
        if filename in listed:
            print(f"[OK]    Verified     : '{filename}' exists on server")
        else:
            print(f"[WARN]  Could not verify '{filename}' in directory listing")

        # Graceful disconnect
        ftp.quit()
        print("[OK]    Disconnected from FTP server")
        print("-" * 50)
        print("[DONE]  File uploaded successfully.")

    except error_perm as e:
        print(f"[ERROR] FTP permission error: {e}")
        sys.exit(1)
    except error_temp as e:
        print(f"[ERROR] FTP temporary error: {e}")
        sys.exit(1)
    except all_errors as e:
        print(f"[ERROR] FTP error: {e}")
        sys.exit(1)
    except OSError as e:
        print(f"[ERROR] OS/network error: {e}")
        sys.exit(1)


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python ftp_upload.py <local_file_path>")
        print("Example: python ftp_upload.py /home/user/report.pdf")
        sys.exit(1)

    local_file_path = sys.argv[1]
    upload_file(local_file_path)


if __name__ == "__main__":
    main()
