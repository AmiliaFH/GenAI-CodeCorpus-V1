#!/usr/bin/env python3

import sys
import os
from ftplib import FTP


HOST = "ftp.example.com"
USER = "ftpuser"
PASSWORD = "ftppass123"


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <local_file>")
        sys.exit(1)

    local_file = sys.argv[1]

    if not os.path.isfile(local_file):
        print(f"Error: File not found: {local_file}")
        sys.exit(1)

    filename = os.path.basename(local_file)

    try:
        print(f"Connecting to FTP server {HOST}...")
        with FTP(HOST) as ftp:
            print("Connection established.")

            ftp.login(USER, PASSWORD)
            print("Login successful.")

            ftp.cwd("/")
            print("Changed to FTP root directory.")

            with open(local_file, "rb") as file:
                ftp.storbinary(f"STOR {filename}", file)

            print(f"Upload successful: {filename}")

    except Exception as error:
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()