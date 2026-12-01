#!/usr/bin/env python3
"""
scrape_links.py — Extract all HTTP/HTTPS hyperlinks from a webpage.

Usage:
    python scrape_links.py <URL>

Example:
    python scrape_links.py https://example.com
"""

import sys
import urllib.request
from html.parser import HTMLParser
from urllib.error import URLError, HTTPError


class LinkParser(HTMLParser):
    """Collect all href values found in <a> tags."""

    def __init__(self):
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "a":
            for attr, value in attrs:
                if attr.lower() == "href" and value:
                    self.links.append(value)


def fetch_page(url: str) -> str:
    """Download a webpage and return its HTML as a string."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; LinkScraper/1.0; "
            "+https://github.com/example/link-scraper)"
        )
    }
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=15) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def extract_links(html: str) -> list[str]:
    """Parse HTML and return only HTTP/HTTPS hrefs, deduplicated and sorted."""
    parser = LinkParser()
    parser.feed(html)

    seen: set[str] = set()
    http_links: list[str] = []
    for link in parser.links:
        normalised = link.strip()
        if normalised.lower().startswith(("http://", "https://")) and normalised not in seen:
            seen.add(normalised)
            http_links.append(normalised)

    return sorted(http_links)


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <URL>", file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]
    if not url.lower().startswith(("http://", "https://")):
        print("Error: URL must begin with http:// or https://", file=sys.stderr)
        sys.exit(1)

    print(f"Fetching: {url}\n")

    try:
        html = fetch_page(url)
    except HTTPError as exc:
        print(f"HTTP error {exc.code}: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except URLError as exc:
        print(f"Failed to reach server: {exc.reason}", file=sys.stderr)
        sys.exit(1)

    links = extract_links(html)

    if links:
        print("HTTP/HTTPS links found:")
        print("-" * 60)
        for link in links:
            print(link)
        print("-" * 60)
    else:
        print("No HTTP/HTTPS links found on this page.")

    print(f"\nTotal: {len(links)} unique link(s)")


if __name__ == "__main__":
    main()
