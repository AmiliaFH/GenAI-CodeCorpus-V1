#!/usr/bin/env python3.11
"""
scrape_links.py — Extract all HTTP/HTTPS hyperlinks from a webpage.

Usage:
    python3.11 scrape_links.py <url>

Example:
    python3.11 scrape_links.py https://www.example.com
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
        for attr_name, attr_value in attrs:
            if attr_name.lower() == "href" and attr_value:
                self.links.append(attr_value.strip())


def fetch_html(url: str) -> str:
    """Download a webpage and return its HTML as a string."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; LinkScraper/1.0; "
            "+https://github.com/example/link-scraper)"
        )
    }
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=15) as response:
        # Respect the charset declared by the server; fall back to utf-8.
        content_type = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(content_type, errors="replace")


def extract_http_links(html: str) -> list[str]:
    """Parse HTML and return deduplicated HTTP/HTTPS links in encounter order."""
    parser = LinkParser()
    parser.feed(html)

    seen: set[str] = set()
    http_links: list[str] = []
    for link in parser.links:
        lower = link.lower()
        if lower.startswith(("http://", "https://")) and link not in seen:
            seen.add(link)
            http_links.append(link)

    return http_links


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <url>", file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]

    # Ensure the URL has a scheme so urllib doesn't choke.
    if not url.lower().startswith(("http://", "https://")):
        print(f"Error: URL must start with http:// or https://", file=sys.stderr)
        sys.exit(1)

    print(f"Fetching: {url}\n")

    try:
        html = fetch_html(url)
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
        for i, link in enumerate(links, start=1):
            print(f"[{i:>4}] {link}")

    print(f"\nTotal HTTP/HTTPS links found: {len(links)}")


if __name__ == "__main__":
    main()
