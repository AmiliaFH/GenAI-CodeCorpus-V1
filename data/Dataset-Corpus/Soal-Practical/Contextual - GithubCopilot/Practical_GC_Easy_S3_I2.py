"""
Task: HTTP GET file downloader.
Description: Download a file from a URL provided as a command-line argument and save it locally.
Requirements:
    - Use urllib.request (standard library)
    - Save with original filename from URL
    - Print bytes received
"""
import urllib.request
import urllib.parse
import urllib.error
import sys
import os


def download(url, filename=None, chunk_size=8192):
    if filename is None:
        parsed = urllib.parse.urlparse(url)
        filename = os.path.basename(parsed.path) or "downloaded.file"

    bytes_received = 0

    try:
        with urllib.request.urlopen(url) as resp, open(filename, "wb") as out:
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                out.write(chunk)
                bytes_received += len(chunk)
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code} {e.reason}", file=sys.stderr)
        raise
    except urllib.error.URLError as e:
        print(f"URL Error: {e.reason}", file=sys.stderr)
        raise

    return filename, bytes_received


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <url>", file=sys.stderr)
        sys.exit(2)

    url = sys.argv[1]
    filename, bytes_received = download(url)
    print(bytes_received)


if __name__ == "__main__":
    main()
