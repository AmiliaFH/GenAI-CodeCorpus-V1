#!/usr/bin/env python3.11
"""
download_file.py — Download a file from a URL via HTTP GET.

Usage:
    python download_file.py <url>

Example:
    python download_file.py https://example.com/archive.zip
"""

import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlparse


def parse_filename(url: str) -> str:
    """Extract the filename from the URL path."""
    path = urlparse(url).path
    name = Path(path).name
    if not name:
        raise ValueError(f"Could not determine a filename from URL: {url!r}")
    return name


def make_progress_hook(filename: str):
    """Return a urllib reporthook that prints a progress bar to stdout."""
    bar_width = 40

    def hook(block_count: int, block_size: int, total_size: int) -> None:
        downloaded = block_count * block_size

        if total_size > 0:
            # Clamp to 100 % in case the last block overshoots
            fraction = min(downloaded / total_size, 1.0)
            filled = int(bar_width * fraction)
            bar = "█" * filled + "░" * (bar_width - filled)
            pct = fraction * 100
            dl_mb = downloaded / 1_048_576
            tot_mb = total_size / 1_048_576
            line = (
                f"\r  [{bar}] {pct:5.1f}%  "
                f"{dl_mb:.2f} / {tot_mb:.2f} MB"
            )
        else:
            # Server didn't send Content-Length
            dl_kb = downloaded / 1_024
            spinner = r"-\|/"[block_count % 4]
            line = f"\r  [{spinner}] {dl_kb:.1f} KB downloaded (size unknown)"

        print(line, end="", flush=True)
        if total_size > 0 and downloaded >= total_size:
            print()  # newline after the final update

    return hook


def download(url: str) -> None:
    filename = parse_filename(url)
    dest = Path(filename)

    print(f"URL      : {url}")
    print(f"Saving to: {dest}")

    hook = make_progress_hook(filename)

    try:
        urllib.request.urlretrieve(url, dest, reporthook=hook)
    except urllib.error.HTTPError as exc:
        print(f"\nHTTP error {exc.code}: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"\nURL error: {exc.reason}", file=sys.stderr)
        sys.exit(1)

    size_mb = dest.stat().st_size / 1_048_576
    print(f"Done. ({size_mb:.2f} MB written to '{dest}')")


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]
    download(url)


if __name__ == "__main__":
    main()
