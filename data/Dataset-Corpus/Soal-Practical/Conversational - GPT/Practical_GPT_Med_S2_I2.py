#!/usr/bin/env python3

import sys
from urllib.request import Request, urlopen
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse


class LinkExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            for attr, value in attrs:
                if attr.lower() == "href" and value:
                    self.links.append(value)


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <URL>")
        sys.exit(1)

    url = sys.argv[1]

    try:
        request = Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urlopen(request, timeout=15) as response:
            content = response.read().decode(
                response.headers.get_content_charset() or "utf-8",
                errors="replace"
            )
            base_url = response.geturl()

        parser = LinkExtractor()
        parser.feed(content)

        http_links = []

        for href in parser.links:
            absolute_url = urljoin(base_url, href)
            scheme = urlparse(absolute_url).scheme.lower()

            if scheme in ("http", "https"):
                http_links.append(absolute_url)

        for link in http_links:
            print(link)

        print(f"\nTotal links found: {len(http_links)}")

    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()