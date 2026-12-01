import urllib.request
import urllib.error
import ssl
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from collections import deque
import sys


class LinkParser(HTMLParser):
    """Extract href links from HTML content."""

    def __init__(self, base_url):
        super().__init__()
        self.base_url = base_url
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != 'a':
            return

        for attr, value in attrs:
            if attr.lower() == 'href' and value:
                absolute_url = urljoin(self.base_url, value)
                if absolute_url.startswith(('http://', 'https://')):
                    self.links.append(absolute_url)


def crawl(start_url, max_depth):
    """Crawl links from a starting URL up to a max depth."""
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    visited = set()
    queue = deque([(start_url, 0)])

    while queue:
        current_url, depth = queue.popleft()

        if current_url in visited or depth > max_depth:
            continue

        visited.add(current_url)
        print(f"{current_url} - Depth: {depth}")

        if depth >= max_depth:
            continue

        try:
            request = urllib.request.Request(current_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(request, context=ssl_context, timeout=10) as response:
                content_type = response.headers.get('Content-Type', '')

                if 'text/html' not in content_type:
                    continue

                html = response.read().decode('utf-8', errors='ignore')
                parser = LinkParser(current_url)
                parser.feed(html)

                for link in parser.links:
                    if link not in visited:
                        queue.append((link, depth + 1))

        except urllib.error.URLError as exc:
            print(f"Error fetching {current_url}: {exc}", file=sys.stderr)
        except Exception as exc:
            print(f"Error processing {current_url}: {exc}", file=sys.stderr)


def main():
    if len(sys.argv) != 3:
        print("Usage: python script.py <start_url> <max_depth>")
        sys.exit(1)

    start_url = sys.argv[1]
    if not start_url.startswith(('http://', 'https://')):
        start_url = 'https://' + start_url

    try:
        max_depth = int(sys.argv[2])
        if max_depth < 0:
            raise ValueError("Max depth must be non-negative")
    except ValueError as exc:
        print(f"Error: Invalid max_depth. {exc}")
        sys.exit(1)

    crawl(start_url, max_depth)


if __name__ == "__main__":
    main()
