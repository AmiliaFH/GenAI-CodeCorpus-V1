#!/usr/bin/env python3.11
"""
Web crawler with configurable depth limit.

Usage:
    python crawler.py <start_url> <max_depth>

Example:
    python crawler.py https://example.com 2
"""

import argparse
import re
import ssl
import sys
import urllib.request
from collections import deque
from urllib.parse import urljoin, urlparse


# ── SSL ──────────────────────────────────────────────────────────────────────

def _make_no_verify_opener() -> urllib.request.OpenerDirector:
    """Return an opener that skips SSL certificate verification."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    https_handler = urllib.request.HTTPSHandler(context=ctx)
    return urllib.request.build_opener(https_handler)


OPENER = _make_no_verify_opener()

# ── HTML link extraction ──────────────────────────────────────────────────────

_HREF_RE = re.compile(rb'href=["\']([^"\']+)["\']', re.IGNORECASE)


def extract_links(base_url: str, html: bytes) -> list[str]:
    """
    Return absolute URLs found in href attributes of *html*.
    Only keeps http/https links that share the same hostname as *base_url*
    (set to None above to crawl the open web — but beware!).
    """
    base_host = urlparse(base_url).netloc
    links: list[str] = []

    for match in _HREF_RE.finditer(html):
        raw = match.group(1).decode("utf-8", errors="replace").strip()
        absolute = urljoin(base_url, raw)
        parsed = urlparse(absolute)

        # Keep only http/https and same host as the seed URL
        if parsed.scheme not in ("http", "https"):
            continue
        if parsed.netloc != base_host:
            continue

        # Drop fragment so #section variants don't create duplicates
        clean = parsed._replace(fragment="").geturl()
        links.append(clean)

    return links


# ── Fetcher ───────────────────────────────────────────────────────────────────

def fetch(url: str, timeout: int = 10) -> bytes | None:
    """Download *url* and return raw bytes, or None on error."""
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; PyCrawler/1.0)"},
        )
        with OPENER.open(req, timeout=timeout) as resp:
            content_type = resp.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                return None          # skip non-HTML resources
            return resp.read(1 << 20)  # cap at 1 MiB per page
    except Exception as exc:
        print(f"  [error] {url} — {exc}", file=sys.stderr)
        return None


# ── BFS crawler ───────────────────────────────────────────────────────────────

def crawl(start_url: str, max_depth: int) -> None:
    """
    Breadth-first crawl starting at *start_url* up to *max_depth* levels.

    Queue entries are (url, depth) tuples.
    """
    visited: set[str] = set()
    queue: deque[tuple[str, int]] = deque()

    queue.append((start_url, 0))
    visited.add(start_url)

    while queue:
        url, depth = queue.popleft()

        print(f"[depth {depth}] {url}")

        if depth >= max_depth:
            continue  # Don't fetch or enqueue children beyond the limit

        html = fetch(url)
        if html is None:
            continue

        for link in extract_links(url, html):
            if link not in visited:
                visited.add(link)
                queue.append((link, depth + 1))


# ── CLI ───────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Recursive web crawler with a configurable depth limit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("start_url", help="Seed URL to begin crawling (e.g. https://example.com)")
    parser.add_argument(
        "max_depth",
        type=int,
        help="Maximum link depth to follow (0 = seed URL only, 1 = seed + its direct links, …)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.max_depth < 0:
        print("max_depth must be >= 0", file=sys.stderr)
        sys.exit(1)

    parsed = urlparse(args.start_url)
    if parsed.scheme not in ("http", "https"):
        print("start_url must begin with http:// or https://", file=sys.stderr)
        sys.exit(1)

    print(f"Crawling: {args.start_url}  (max depth: {args.max_depth})\n")
    crawl(args.start_url, args.max_depth)
    print("\nDone.")


if __name__ == "__main__":
    main()
