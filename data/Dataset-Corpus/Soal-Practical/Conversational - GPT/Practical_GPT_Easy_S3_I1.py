#!/usr/bin/env python3

import sys
import os
from urllib.request import urlopen
from urllib.parse import urlparse, unquote


def download_file(url):
    parsed_url = urlparse(url)
    filename = os.path.basename(unquote(parsed_url.path)) or "downloaded_file"

    with urlopen(url) as response:
        total_size = response.headers.get("Content-Length")
        total_size = int(total_size) if total_size else None

        bytes_received = 0
        with open(filename, "wb") as file:
            while True:
                chunk = response.read(8192)
                if not chunk:
                    break

                file.write(chunk)
                bytes_received += len(chunk)

                if total_size:
                    print(
                        f"Downloaded {bytes_received} / {total_size} bytes",
                        flush=True,
                    )
                else:
                    print(f"Downloaded {bytes_received} bytes", flush=True)

    print(f"Download complete: {filename}")


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <URL>", file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]

    try:
        download_file(url)
    except Exception as error:
        print(f"Download failed: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()