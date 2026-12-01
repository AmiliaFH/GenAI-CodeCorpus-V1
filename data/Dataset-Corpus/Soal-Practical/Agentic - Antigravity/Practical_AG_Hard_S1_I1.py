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

def _make_unverified_context() -> ssl.SSLContext:
    """Return an SSL context with certificate verification disabled."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


_SSL_CTX = _make_unverified_context()


# ── HTTP ─────────────────────────────────────────────────────────────────────

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; PyCrawler/1.0; "
        "+https://github.com/example/pycrawler)"
    )
}

_LINK_RE = re.compile(
    rb'<a[^>]+href=["\']([^"\'#][^"\']*)["\']',
    re.IGNORECASE,
)


def fetch_links(url: str) -> list[str]:
    """
    Fetch *url* and return all absolute hrefs found in <a> tags.
    Returns an empty list on any error (network, encoding, non-HTML, etc.).
    """
    req = urllib.request.Request(url, headers=_HEADERS)
    try:
        with urllib.request.urlopen(req, context=_SSL_CTX, timeout=10) as resp:
            content_type = resp.headers.get_content_type()
            if "html" not in content_type:
                return []
            raw: bytes = resp.read()
    except Exception as exc:
        print(f"  [error] {url} — {exc}", file=sys.stderr)
        return []

    links: list[str] = []
    for match in _LINK_RE.finditer(raw):
        try:
            href = match.group(1).decode("utf-8", errors="ignore").strip()
        except Exception:
            continue

        absolute = urljoin(url, href)

        # Keep only http / https
        parsed = urlparse(absolute)
        if parsed.scheme not in ("http", "https"):
            continue

        # Drop fragments and normalise
        clean = parsed._replace(fragment="").geturl()
        links.append(clean)

    return links


# ── Crawler ───────────────────────────────────────────────────────────────────

def crawl(start_url: str, max_depth: int) -> None:
    """
    BFS crawl starting at *start_url* up to *max_depth* levels deep.
    Prints every discovered URL together with its depth.
    """
    visited: set[str] = set()
    # Each queue item is (url, depth)
    queue: deque[tuple[str, int]] = deque([(start_url, 0)])
    visited.add(start_url)

    print(f"[depth 0] {start_url}")

    while queue:
        current_url, depth = queue.popleft()

        if depth >= max_depth:
            continue  # Do not expand beyond the depth limit

        child_depth = depth + 1
        links = fetch_links(current_url)

        for link in links:
            if link in visited:
                continue
            visited.add(link)
            print(f"[depth {child_depth}] {link}")
            queue.append((link, child_depth))

    print(f"\nCrawl complete — {len(visited)} unique URL(s) discovered.")


# ── CLI ───────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Recursive web crawler with a configurable depth limit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "start_url",
        help="The URL to begin crawling from (e.g. https://example.com).",
    )
    parser.add_argument(
        "max_depth",
        type=int,
        help="How many link-hops deep to follow (0 = only the start URL).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.max_depth < 0:
        print("Error: max_depth must be >= 0.", file=sys.stderr)
        sys.exit(1)

    parsed = urlparse(args.start_url)
    if parsed.scheme not in ("http", "https"):
        print(
            "Error: start_url must begin with http:// or https://",
            file=sys.stderr,
        )
        sys.exit(1)

    print(f"Starting crawl: {args.start_url}  (max depth: {args.max_depth})\n")
    crawl(args.start_url, args.max_depth)


if __name__ == "__main__":
    main()
