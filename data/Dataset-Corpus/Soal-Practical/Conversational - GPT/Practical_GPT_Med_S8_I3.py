import sys
from ftplib import FTP
from pathlib import Path

host = "ftp.example.com"
user = "ftpuser"
password = "ftppass123"


def main():
    if len(sys.argv) != 2:
        print(f"Usage: python {Path(sys.argv[0]).name} <local_file>")
        sys.exit(1)

    local_file = Path(sys.argv[1])

    if not local_file.is_file():
        print(f"Error: File not found: {local_file}")
        sys.exit(1)

    try:
        print(f"Connecting to FTP server: {host}")
        with FTP(host) as ftp:
            ftp.login(user=user, passwd=password)
            print("Connected and authenticated successfully.")

            ftp.cwd("/")
            remote_file = "/" + local_file.name

            print(f"Uploading '{local_file}' to '{remote_file}'...")
            with local_file.open("rb") as file:
                ftp.storbinary(f"STOR {remote_file}", file)

            print(f"Upload successful: {remote_file}")

    except Exception as error:
        print(f"FTP error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()