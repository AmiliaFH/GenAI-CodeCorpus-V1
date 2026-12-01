from urllib.request import urlopen, Request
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
				self.links.append(value)


def fetch_url(url: str) -> str:
	req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
	with urlopen(req) as resp:
		charset = resp.headers.get_content_charset() or 'utf-8'
		return resp.read().decode(charset, errors='replace')


def main() -> None:
	if len(sys.argv) != 2:
		print(f"Usage: {sys.argv[0]} <url>", file=sys.stderr)
		sys.exit(2)

	url = sys.argv[1]
	try:
		html = fetch_url(url)
	except Exception as e:
		print(f"Error fetching {url}: {e}", file=sys.stderr)
		sys.exit(1)

	parser = LinkExtractor()
	parser.feed(html)

	http_links = [l for l in parser.links if l.startswith('http://') or l.startswith('https://')]

	for link in http_links:
		print(link)

	print(f"Total: {len(http_links)}")


if __name__ == '__main__':
	main()

