#!/usr/bin/env python3

import sys
import ssl
from urllib.parse import urljoin, urldefrag
from urllib.request import Request, urlopen
from html.parser import HTMLParser


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            for name, value in attrs:
                if name.lower() == "href" and value:
                    self.links.append(value)


class WebCrawler:
    def __init__(self, max_depth):
        self.max_depth = max_depth
        self.visited = set()

        # Disable SSL certificate verification as requested.
        self.ssl_context = ssl._create_unverified_context()

    def fetch_links(self, url):
        try:
            request = Request(
                url,
                headers={
                    "User-Agent": "Python-WebCrawler/1.0"
                }
            )

            with urlopen(
                request,
                timeout=10,
                context=self.ssl_context
            ) as response:
                content_type = response.headers.get_content_type()

                if content_type != "text/html":
                    return []

                charset = response.headers.get_content_charset() or "utf-8"
                html = response.read().decode(charset, errors="replace")

            parser = LinkParser()
            parser.feed(html)

            links = []
            for href in parser.links:
                absolute_url = urljoin(url, href)
                absolute_url, _ = urldefrag(absolute_url)

                if absolute_url.startswith(("http://", "https://")):
                    links.append(absolute_url)

            return links

        except Exception as exc:
            print(f"Error crawling {url}: {exc}", file=sys.stderr)
            return []

    def crawl(self, url, depth=0):
        url, _ = urldefrag(url)

        if url in self.visited or depth > self.max_depth:
            return

        if not url.startswith(("http://", "https://")):
            return

        self.visited.add(url)
        print(f"Depth {depth}: {url}")

        if depth >= self.max_depth:
            return

        links = self.fetch_links(url)

        for link in links:
            if link not in self.visited:
                self.crawl(link, depth + 1)


def main():
    if len(sys.argv) != 3:
        print(
            f"Usage: {sys.argv[0]} <starting_url> <max_depth>",
            file=sys.stderr
        )
        sys.exit(1)

    start_url = sys.argv[1]

    try:
        max_depth = int(sys.argv[2])
        if max_depth < 0:
            raise ValueError
    except ValueError:
        print("Error: max_depth must be a non-negative integer.", file=sys.stderr)
        sys.exit(1)

    if not start_url.startswith(("http://", "https://")):
        print(
            "Error: starting_url must use HTTP or HTTPS.",
            file=sys.stderr
        )
        sys.exit(1)

    crawler = WebCrawler(max_depth)
    crawler.crawl(start_url)


if __name__ == "__main__":
    main()