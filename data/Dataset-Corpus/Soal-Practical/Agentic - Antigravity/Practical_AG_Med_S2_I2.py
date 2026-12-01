#!/usr/bin/env python3.11
"""
scrape_links.py — Extract all HTTP/HTTPS hyperlinks from a webpage.

Usage:
    python3 scrape_links.py <URL>

Example:
    python3 scrape_links.py https://example.com
"""

import sys
import urllib.request
from html.parser import HTMLParser
from urllib.error import URLError, HTTPError


class LinkParser(HTMLParser):
    """Minimal HTML parser that collects href values from <a> tags."""

    def __init__(self):
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        for name, value in attrs:
            if name.lower() == "href" and value:
                self.links.append(value.strip())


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


def extract_http_links(html: str) -> list[str]:
    """Parse HTML and return only HTTP/HTTPS links, deduped and sorted."""
    parser = LinkParser()
    parser.feed(html)

    seen: set[str] = set()
    filtered: list[str] = []
    for link in parser.links:
        lowered = link.lower()
        if lowered.startswith("http://") or lowered.startswith("https://"):
            if link not in seen:
                seen.add(link)
                filtered.append(link)

    return sorted(filtered)


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: python3 {sys.argv[0]} <URL>", file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]
    if not url.lower().startswith(("http://", "https://")):
        print("Error: URL must start with http:// or https://", file=sys.stderr)
        sys.exit(1)

    print(f"Fetching: {url}\n")

    try:
        html = fetch_page(url)
    except HTTPError as exc:
        print(f"HTTP error {exc.code}: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except URLError as exc:
        print(f"URL error: {exc.reason}", file=sys.stderr)
        sys.exit(1)
    except TimeoutError:
        print("Error: Request timed out.", file=sys.stderr)
        sys.exit(1)

    links = extract_http_links(html)

    if not links:
        print("No HTTP/HTTPS links found.")
    else:
        for link in links:
            print(link)

    print(f"\nTotal links found: {len(links)}")


if __name__ == "__main__":
    main()
