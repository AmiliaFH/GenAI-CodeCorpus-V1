"""
Task: Webpage hyperlink extractor.
Description: Download a webpage and extract all HTTP/HTTPS href links from <a> tags.
Requirements:
    - Use urllib.request and html.parser
    - Accept URL as CLI arg
    - Print HTTP/HTTPS links only
    - Print total count
"""
from urllib.request import urlopen
from urllib.error import URLError, HTTPError
from html.parser import HTMLParser
import sys


class LinkExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != 'a':
            return
        for name, value in attrs:
            if name.lower() == 'href' and value:
                if value.startswith('http://') or value.startswith('https://'):
                    self.links.append(value)


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <URL>")
        sys.exit(2)

    url = sys.argv[1]
    try:
        with urlopen(url) as resp:
            data = resp.read()
            charset = resp.headers.get_content_charset()
            if charset:
                html = data.decode(charset, errors='replace')
            else:
                try:
                    html = data.decode('utf-8')
                except Exception:
                    html = data.decode('latin-1', errors='replace')
    except HTTPError as e:
        print(f"HTTP error: {e.code} {e.reason}", file=sys.stderr)
        sys.exit(1)
    except URLError as e:
        print(f"URL error: {e.reason}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Failed to fetch URL: {e}", file=sys.stderr)
        sys.exit(1)

    parser = LinkExtractor()
    parser.feed(html)

    for link in parser.links:
        print(link)

    print(f"Total: {len(parser.links)}")


if __name__ == '__main__':
    main()
