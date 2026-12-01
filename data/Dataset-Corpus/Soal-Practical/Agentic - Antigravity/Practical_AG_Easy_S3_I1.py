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
import urllib.parse
import urllib.error
import os
import time


def parse_filename(url: str) -> str:
    """Extract the filename from the URL path, falling back to 'downloaded_file'."""
    path = urllib.parse.urlparse(url).path
    name = os.path.basename(path)
    return name if name else "downloaded_file"


def make_progress_hook(filename: str, start_time: float):
    """
    Return a reporthook compatible with urllib.request.urlretrieve.

    The hook is called with (blocks_transferred, block_size, total_size).
    total_size is -1 when the server does not send Content-Length.
    """
    def hook(blocks: int, block_size: int, total_size: int) -> None:
        downloaded = blocks * block_size
        elapsed = time.monotonic() - start_time
        speed = downloaded / elapsed if elapsed > 0 else 0.0

        if total_size > 0:
            pct = min(downloaded / total_size * 100, 100.0)
            bar_len = 30
            filled = int(bar_len * pct / 100)
            bar = "█" * filled + "░" * (bar_len - filled)
            print(
                f"\r  [{bar}] {pct:5.1f}%  "
                f"{_fmt_bytes(downloaded)} / {_fmt_bytes(total_size)}  "
                f"({_fmt_bytes(speed)}/s)",
                end="",
                flush=True,
            )
        else:
            # Unknown total size — just show bytes downloaded and speed
            print(
                f"\r  Downloaded {_fmt_bytes(downloaded)}  ({_fmt_bytes(speed)}/s)   ",
                end="",
                flush=True,
            )

    return hook


def _fmt_bytes(n: float) -> str:
    """Return a human-readable byte count string."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(n) < 1024.0:
            return f"{n:,.1f} {unit}"
        n /= 1024.0
    return f"{n:,.1f} PB"


def download(url: str) -> None:
    filename = parse_filename(url)
    dest = os.path.join(os.getcwd(), filename)

    print(f"URL      : {url}")
    print(f"Saving to: {dest}")
    print()

    start = time.monotonic()
    try:
        urllib.request.urlretrieve(
            url,
            filename=dest,
            reporthook=make_progress_hook(filename, start),
        )
    except urllib.error.HTTPError as exc:
        print(f"\n\nHTTP error {exc.code}: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"\n\nFailed to reach server: {exc.reason}", file=sys.stderr)
        sys.exit(1)

    elapsed = time.monotonic() - start
    size = os.path.getsize(dest)

    print(f"\n\nDone — {_fmt_bytes(size)} in {elapsed:.1f}s  "
          f"(avg {_fmt_bytes(size / elapsed if elapsed > 0 else 0)}/s)")
    print(f"Saved: {dest}")


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] in {"-h", "--help"}:
        print(__doc__.strip())
        sys.exit(0 if sys.argv[1:] and sys.argv[1] in {"-h", "--help"} else 1)

    download(sys.argv[1])


if __name__ == "__main__":
    main()
