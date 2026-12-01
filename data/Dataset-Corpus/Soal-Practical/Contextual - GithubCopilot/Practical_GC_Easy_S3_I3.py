"""
Task: HTTP GET file downloader.
Description: Download a file from a URL provided as a command-line argument and save it locally.
Requirements:
	- Use urllib.request (standard library)
	- Save with original filename from URL
	- Print bytes received
"""
import urllib.request
import urllib.parse
import urllib.error
import sys
import os
import ssl


def get_filename_from_url(url: str) -> str:
	parsed = urllib.parse.urlparse(url)
	filename = os.path.basename(parsed.path)
	if not filename:
		filename = "index.html"
	return filename


def download(url: str, dest_filename: str | None = None, chunk_size: int = 8192) -> tuple[str, int]:
	if dest_filename is None:
		dest_filename = get_filename_from_url(url)
	try:
		parsed = urllib.parse.urlparse(url)
		context = None
		if parsed.scheme == "https":
			context = ssl._create_unverified_context()
		with urllib.request.urlopen(url, context=context) as resp:
			with open(dest_filename, "wb") as out:
				total = 0
				while True:
					chunk = resp.read(chunk_size)
					if not chunk:
						break
					out.write(chunk)
					total += len(chunk)
		print(total)
		return dest_filename, total
	except urllib.error.HTTPError as e:
		print(f"HTTP Error: {e.code} {e.reason}", file=sys.stderr)
		raise
	except urllib.error.URLError as e:
		print(f"URL Error: {e.reason}", file=sys.stderr)
		raise


def main() -> None:
	if len(sys.argv) < 2:
		print("Usage: python Practical_GC_Easy_S3_I3.py <URL>", file=sys.stderr)
		sys.exit(2)
	url = sys.argv[1]
	try:
		download(url)
	except Exception:
		sys.exit(1)


if __name__ == "__main__":
	main()

