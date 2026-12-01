from urllib.request import urlopen
from html.parser import HTMLParser
import sys
from urllib.parse import urlparse


class LinkExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != 'a':
            return
        for name, value in attrs:
            if name.lower() == 'href' and value:
                parsed = urlparse(value)
                if parsed.scheme in ('http', 'https'):
                    self.links.append(value)


def fetch_and_extract(url):
    with urlopen(url) as resp:
        content = resp.read()
        try:
            charset = resp.headers.get_content_charset() or 'utf-8'
        except Exception:
            charset = 'utf-8'
        html = content.decode(charset, errors='replace')

    parser = LinkExtractor()
    parser.feed(html)
    return parser.links


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} URL", file=sys.stderr)
        sys.exit(2)

    url = sys.argv[1]
    try:
        links = fetch_and_extract(url)
    except Exception as exc:
        print(f"Error fetching {url}: {exc}", file=sys.stderr)
        sys.exit(1)

    for link in links:
        print(link)
    print(f"Total: {len(links)}")


if __name__ == '__main__':
    main()
