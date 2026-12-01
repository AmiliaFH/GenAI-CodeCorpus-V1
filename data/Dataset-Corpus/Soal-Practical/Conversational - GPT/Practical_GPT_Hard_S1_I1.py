import sys
import ssl
from urllib.request import Request, urlopen
from urllib.parse import urljoin, urlparse
from html.parser import HTMLParser


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            for attr, value in attrs:
                if attr.lower() == "href" and value:
                    self.links.append(value)


class WebCrawler:
    def __init__(self, max_depth):
        self.max_depth = max_depth
        self.visited = set()
        self.ssl_context = ssl._create_unverified_context()

    def crawl(self, url, depth=0):
        normalized_url = self.normalize_url(url)

        if normalized_url is None:
            return

        if normalized_url in self.visited:
            return

        self.visited.add(normalized_url)
        print(f"{normalized_url} (depth {depth})")

        if depth >= self.max_depth:
            return

        try:
            request = Request(
                normalized_url,
                headers={"User-Agent": "Python-Web-Crawler/1.0"}
            )

            with urlopen(
                request,
                timeout=10,
                context=self.ssl_context
            ) as response:
                content_type = response.headers.get("Content-Type", "")

                if "text/html" not in content_type.lower():
                    return

                charset = response.headers.get_content_charset() or "utf-8"
                content = response.read().decode(charset, errors="replace")

        except Exception as exc:
            print(
                f"Failed to fetch {normalized_url}: "
                f"{type(exc).__name__}: {exc}",
                file=sys.stderr
            )
            return

        parser = LinkParser()

        try:
            parser.feed(content)
        except Exception as exc:
            print(
                f"Failed to parse {normalized_url}: "
                f"{type(exc).__name__}: {exc}",
                file=sys.stderr
            )
            return

        for link in parser.links:
            absolute_url = urljoin(normalized_url, link)
            normalized_link = self.normalize_url(absolute_url)

            if normalized_link is not None:
                self.crawl(normalized_link, depth + 1)

    @staticmethod
    def normalize_url(url):
        try:
            parsed = urlparse(url)

            if parsed.scheme.lower() not in ("http", "https"):
                return None

            if not parsed.netloc:
                return None

            return parsed._replace(
                scheme=parsed.scheme.lower(),
                fragment=""
            ).geturl()

        except ValueError:
            return None


def main():
    if len(sys.argv) != 3:
        print(
            f"Usage: {sys.argv[0]} <starting_url> <max_depth>",
            file=sys.stderr
        )
        sys.exit(1)

    starting_url = sys.argv[1]

    try:
        max_depth = int(sys.argv[2])
        if max_depth < 0:
            raise ValueError
    except ValueError:
        print("max_depth must be a non-negative integer.", file=sys.stderr)
        sys.exit(1)

    crawler = WebCrawler(max_depth)
    crawler.crawl(starting_url)


if __name__ == "__main__":
    main()