#!/usr/bin/env python3.11
"""
download.py — Download a file from a URL via HTTP GET.

Usage:
    python3 download.py <URL>

Example:
    python3 download.py https://example.com/file.zip
"""

import sys
import os
import urllib.request
from urllib.parse import urlparse
from urllib.error import URLError, HTTPError


def progress_hook(block_num: int, block_size: int, total_size: int) -> None:
    """
    Callback passed to urlretrieve; called on every downloaded chunk.

    Args:
        block_num:   Number of blocks transferred so far.
        block_size:  Block size in bytes.
        total_size:  Total file size reported by the server (-1 if unknown).
    """
    downloaded = block_num * block_size

    if total_size > 0:
        percent = min(downloaded / total_size * 100, 100.0)
        bar_len = 40
        filled = int(bar_len * percent / 100)
        bar = "█" * filled + "░" * (bar_len - filled)
        mb_down = downloaded / 1_048_576
        mb_total = total_size / 1_048_576
        print(
            f"\r  [{bar}] {percent:5.1f}%  {mb_down:.2f} / {mb_total:.2f} MB",
            end="",
            flush=True,
        )
    else:
        # Server didn't send Content-Length; just show bytes downloaded.
        mb_down = downloaded / 1_048_576
        print(f"\r  Downloaded {mb_down:.2f} MB …", end="", flush=True)


def filename_from_url(url: str) -> str:
    """
    Extract the filename from the last path segment of a URL.
    Falls back to 'downloaded_file' when the URL has no usable filename.
    """
    path = urlparse(url).path
    name = os.path.basename(path)
    return name if name else "downloaded_file"


def download(url: str) -> None:
    filename = filename_from_url(url)
    dest = os.path.join(os.getcwd(), filename)

    print(f"URL      : {url}")
    print(f"Saving to: {dest}")
    print()

    try:
        urllib.request.urlretrieve(url, dest, reporthook=progress_hook)
    except HTTPError as exc:
        print(f"\nHTTP error {exc.code}: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except URLError as exc:
        print(f"\nURL error: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except OSError as exc:
        print(f"\nFile error: {exc}", file=sys.stderr)
        sys.exit(1)

    size_bytes = os.path.getsize(dest)
    size_mb = size_bytes / 1_048_576
    print(f"\n\nDone — {size_bytes:,} bytes ({size_mb:.2f} MB) saved to '{filename}'")


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {os.path.basename(sys.argv[0])} <URL>", file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]

    # Basic sanity-check: must look like an HTTP(S) URL.
    scheme = urlparse(url).scheme
    if scheme not in ("http", "https"):
        print(
            f"Error: unsupported scheme '{scheme}'. "
            "Only http and https URLs are accepted.",
            file=sys.stderr,
        )
        sys.exit(1)

    download(url)


if __name__ == "__main__":
    main()
