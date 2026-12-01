#!/usr/bin/env python3.11
"""
Web Crawler with configurable depth limit.

Usage:
    python crawler.py <start_url> <max_depth>

Example:
    python crawler.py https://example.com 2
"""

import argparse
import ssl
import sys
import urllib.request
from collections import deque
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse


# ── SSL ──────────────────────────────────────────────────────────────────────

def _build_no_verify_opener() -> urllib.request.OpenerDirector:
    """Return an opener that skips SSL certificate verification."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    https_handler = urllib.request.HTTPSHandler(context=ctx)
    return urllib.request.build_opener(https_handler)


_OPENER = _build_no_verify_opener()


# ── HTML link extraction ──────────────────────────────────────────────────────

class _LinkParser(HTMLParser):
    """Minimal parser that collects href values from <a> tags."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            for name, value in attrs:
                if name == "href" and value:
                    self.links.append(value)


def _extract_links(html: str, base_url: str) -> list[str]:
    """Return absolute URLs found in *html*, resolved against *base_url*."""
    parser = _LinkParser()
    parser.feed(html)

    links: list[str] = []
    for raw in parser.links:
        try:
            absolute = urljoin(base_url, raw)
            parsed = urlparse(absolute)
            # Keep only http/https links; strip fragments
            if parsed.scheme in ("http", "https"):
                clean = parsed._replace(fragment="").geturl()
                links.append(clean)
        except ValueError:
            continue
    return links


# ── Fetching ──────────────────────────────────────────────────────────────────

def _fetch_html(url: str, timeout: int = 10) -> str | None:
    """
    Fetch *url* and return the decoded body, or None on any error.
    Only pages whose Content-Type indicates HTML are returned.
    """
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; PyCrawler/1.0)"},
        )
        with _OPENER.open(req, timeout=timeout) as resp:
            content_type = resp.headers.get_content_type()
            if "html" not in content_type:
                return None
            charset = resp.headers.get_content_charset(failobj="utf-8")
            return resp.read().decode(charset, errors="replace")
    except Exception as exc:
        print(f"  [error] {url} — {exc}", file=sys.stderr)
        return None


# ── Crawler ───────────────────────────────────────────────────────────────────

def crawl(start_url: str, max_depth: int) -> None:
    """
    BFS crawl starting from *start_url* up to *max_depth* levels deep.

    Each discovered URL is printed with its depth:
        [depth=N] https://...
    """
    visited: set[str] = set()
    # Queue entries: (url, depth)
    queue: deque[tuple[str, int]] = deque([(start_url, 0)])

    while queue:
        url, depth = queue.popleft()

        if url in visited:
            continue
        visited.add(url)

        print(f"[depth={depth}] {url}")

        if depth >= max_depth:
            continue

        html = _fetch_html(url)
        if html is None:
            continue

        for link in _extract_links(html, url):
            if link not in visited:
                queue.append((link, depth + 1))


# ── CLI ───────────────────────────────────────────────────────────────────────

def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Recursive web crawler with a configurable depth limit.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("start_url", help="URL to begin crawling from")
    parser.add_argument(
        "max_depth",
        type=int,
        help="Maximum link-follow depth (0 = fetch start URL only)",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()

    if args.max_depth < 0:
        print("Error: max_depth must be >= 0", file=sys.stderr)
        sys.exit(1)

    # Ensure the start URL has a scheme
    start = args.start_url
    if not start.startswith(("http://", "https://")):
        start = "https://" + start

    print(f"Crawling from: {start}  (max depth: {args.max_depth})\n")
    crawl(start, args.max_depth)


if __name__ == "__main__":
    main()
