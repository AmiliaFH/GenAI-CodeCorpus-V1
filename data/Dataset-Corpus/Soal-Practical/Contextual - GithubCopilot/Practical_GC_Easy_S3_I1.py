"""
Task: HTTP GET file downloader.
Description: Download a file from a URL provided as a command-line argument and save it locally.
Requirements:
    - Use urllib.request (standard library)
    - Save with original filename from URL
    - Print bytes received
"""

import os
import re
import sys
import urllib.request
from urllib.parse import urlparse, unquote


def _get_filename_from_cd(cd_header: str) -> str | None:
    if not cd_header:
        return None
    m = re.search(r'filename\*?=([^;]+)', cd_header)
    if not m:
        return None
    filename = m.group(1).strip()
    # Remove charset'' prefix used in RFC5987 (e.g. UTF-8''fname)
    if "''" in filename:
        filename = filename.split("''", 1)[-1]
    # Strip quotes
    if filename.startswith('"') and filename.endswith('"'):
        filename = filename[1:-1]
    return unquote(filename)


def get_filename(url: str, resp) -> str:
    # Try Content-Disposition header first
    cd = None
    try:
        cd = resp.getheader('Content-Disposition')
    except Exception:
        try:
            cd = resp.headers.get('Content-Disposition')
        except Exception:
            cd = None

    name = _get_filename_from_cd(cd)
    if name:
        return name

    # Fallback to URL path basename
    path = urlparse(url).path
    base = os.path.basename(path)
    if base:
        return unquote(base)

    # Last resort
    return 'downloaded.file'


def download(url: str, chunk_size: int = 8192) -> tuple[str, int]:
    with urllib.request.urlopen(url) as resp:
        filename = get_filename(url, resp)
        total = 0
        with open(filename, 'wb') as out:
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                out.write(chunk)
                total += len(chunk)
    return filename, total


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print('Usage: python3 Practical_GC_Easy_S3_I1.py <URL>', file=sys.stderr)
        return 2

    url = argv[1]
    try:
        filename, total = download(url)
        print(total)
        return 0
    except Exception as e:
        print(f'Error downloading {url}: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
