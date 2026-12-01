#!/usr/bin/env python3

import argparse
import ssl
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urldefrag, urlparse
from urllib.request import Request, urlopen


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "a":
            return

        for name, value in attrs:
            if name.lower() == "href" and value:
                self.links.append(value)
                break


class WebCrawler:
    def __init__(self, max_depth):
        self.max_depth = max_depth
        self.visited = set()

        # Disable SSL certificate verification as requested.
        self.ssl_context = ssl._create_unverified_context()

    def fetch_links(self, url):
        request = Request(
            url,
            headers={
                "User-Agent": "Python-WebCrawler/1.0"
            },
        )

        try:
            with urlopen(
                request,
                timeout=10,
                context=self.ssl_context
            ) as response:
                content_type = response.headers.get_content_type()

                if content_type != "text/html":
                    return []

                charset = response.headers.get_content_charset() or "utf-8"
                data = response.read()

                html = data.decode(charset, errors="replace")

        except Exception as exc:
            print(f"Error fetching {url}: {exc}", file=sys.stderr)
            return []

        parser = LinkParser()

        try:
            parser.feed(html)
        except Exception as exc:
            print(f"Error parsing {url}: {exc}", file=sys.stderr)
            return []

        return parser.links

    @staticmethod
    def normalize_url(base_url, link):
        absolute_url = urljoin(base_url, link)
        absolute_url, _ = urldefrag(absolute_url)

        parsed = urlparse(absolute_url)

        if parsed.scheme.lower() not in ("http", "https"):
            return None

        if not parsed.netloc:
            return None

        return absolute_url

    def crawl(self, start_url):
        self._crawl(start_url, 0)

    def _crawl(self, url, depth):
        url = self.normalize_url(url, url)

        if url is None or url in self.visited:
            return

        self.visited.add(url)
        print(f"[Depth {depth}] {url}")

        if depth >= self.max_depth:
            return

        links = self.fetch_links(url)

        for link in links:
            next_url = self.normalize_url(url, link)

            if next_url is not None and next_url not in self.visited:
                self._crawl(next_url, depth + 1)


def main():
    parser = argparse.ArgumentParser(
        description="A simple recursive HTTP/HTTPS web crawler."
    )

    parser.add_argument(
        "start_url",
        help="Starting URL to crawl"
    )

    parser.add_argument(
        "max_depth",
        type=int,
        help="Maximum crawl depth (0 means only the starting URL)"
    )

    args = parser.parse_args()

    if args.max_depth < 0:
        parser.error("max_depth must be a non-negative integer")

    parsed = urlparse(args.start_url)

    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        parser.error("start_url must be a valid HTTP or HTTPS URL")

    crawler = WebCrawler(args.max_depth)
    crawler.crawl(args.start_url)


if __name__ == "__main__":
    main()