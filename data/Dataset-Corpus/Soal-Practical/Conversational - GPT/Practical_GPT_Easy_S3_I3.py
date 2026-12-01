#!/usr/bin/env python3

import sys
import os
from urllib.request import urlopen
from urllib.parse import urlparse, unquote


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <URL>", file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]

    parsed = urlparse(url)
    filename = os.path.basename(unquote(parsed.path))

    if not filename:
        print("Error: URL does not contain a filename.", file=sys.stderr)
        sys.exit(1)

    try:
        with urlopen(url) as response, open(filename, "wb") as output:
            total_received = 0
            chunk_size = 8192

            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break

                output.write(chunk)
                total_received += len(chunk)
                print(f"Bytes received: {total_received}", flush=True)

        print(f"Download complete: {filename}")

    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()