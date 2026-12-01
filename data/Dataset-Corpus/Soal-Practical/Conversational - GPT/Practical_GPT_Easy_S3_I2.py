#!/usr/bin/env python3

import sys
import os
import urllib.request
from urllib.parse import urlparse, unquote


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <URL>", file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]

    parsed = urlparse(url)
    filename = os.path.basename(unquote(parsed.path))

    if not filename:
        filename = "downloaded_file"

    try:
        with urllib.request.urlopen(url) as response:
            total_size = response.headers.get("Content-Length")
            total_size = int(total_size) if total_size else None

            bytes_received = 0

            with open(filename, "wb") as output_file:
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break

                    output_file.write(chunk)
                    bytes_received += len(chunk)

                    if total_size:
                        percentage = (bytes_received / total_size) * 100
                        print(
                            f"\rDownloaded: {bytes_received} / "
                            f"{total_size} bytes ({percentage:.1f}%)",
                            end="",
                            flush=True,
                        )
                    else:
                        print(
                            f"\rDownloaded: {bytes_received} bytes",
                            end="",
                            flush=True,
                        )

        print(f"\nDownload complete: {filename}")

    except urllib.error.HTTPError as error:
        print(f"HTTP error {error.code}: {error.reason}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as error:
        print(f"URL error: {error.reason}", file=sys.stderr)
        sys.exit(1)
    except OSError as error:
        print(f"File error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()