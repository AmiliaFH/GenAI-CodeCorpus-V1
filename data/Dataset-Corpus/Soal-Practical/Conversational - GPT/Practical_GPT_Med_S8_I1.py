import argparse
import os
from ftplib import FTP


HOST = "ftp.example.com"
USER = "ftpuser"
PASSWORD = "ftppass123"


def main():
    parser = argparse.ArgumentParser(
        description="Upload a local file to the root directory of an FTP server."
    )
    parser.add_argument("file_path", help="Path to the local file to upload")
    args = parser.parse_args()

    file_path = os.path.abspath(args.file_path)

    if not os.path.isfile(file_path):
        print(f"Error: File not found: {file_path}")
        raise SystemExit(1)

    file_name = os.path.basename(file_path)

    ftp = FTP()

    try:
        print(f"Connecting to FTP server {HOST}...")
        ftp.connect(HOST)
        ftp.login(USER, PASSWORD)
        print("Connection successful.")

        ftp.cwd("/")
        print(f"Uploading '{file_name}' to the FTP root directory...")

        with open(file_path, "rb") as file:
            ftp.storbinary(f"STOR {file_name}", file)

        print(f"Upload successful: '{file_name}'")

    except Exception as error:
        print(f"FTP error: {error}")
        raise SystemExit(1)

    finally:
        try:
            if ftp.sock is not None:
                ftp.quit()
                print("FTP connection closed.")
        except Exception:
            ftp.close()


if __name__ == "__main__":
    main()