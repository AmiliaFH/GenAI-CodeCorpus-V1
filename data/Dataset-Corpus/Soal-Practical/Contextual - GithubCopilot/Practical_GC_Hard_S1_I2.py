import urllib.request
import urllib.error
import ssl
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from collections import deque
import sys


class LinkParser(HTMLParser):
    """HTML parser to extract links from a page."""
    
    def __init__(self):
        super().__init__()
        self.links = []
    
    def handle_starttag(self, tag, attrs):
        """Extract href from anchor tags."""
        if tag == 'a':
            for attr, value in attrs:
                if attr == 'href' and value:
                    self.links.append(value)


def get_links_from_url(url, ssl_context):
    """
    Fetch a URL and extract all links from it.
    
    Args:
        url: URL to fetch
        ssl_context: SSL context with verification disabled
    
    Returns:
        List of absolute URLs found on the page
    """
    try:
        request = urllib.request.Request(url)
        request.add_header('User-Agent', 'Mozilla/5.0')
        
        with urllib.request.urlopen(request, context=ssl_context, timeout=5) as response:
            html_content = response.read().decode('utf-8', errors='ignore')
        
        parser = LinkParser()
        parser.feed(html_content)
        
        # Convert relative URLs to absolute URLs and filter valid ones
        base_domain = urlparse(url).netloc
        valid_links = []
        
        for link in parser.links:
            absolute_url = urljoin(url, link)
            # Only crawl links from the same domain
            if urlparse(absolute_url).netloc == base_domain:
                valid_links.append(absolute_url)
        
        return valid_links
    
    except urllib.error.URLError as e:
        print(f"Error fetching {url}: {e}", file=sys.stderr)
        return []
    except Exception as e:
        print(f"Unexpected error fetching {url}: {e}", file=sys.stderr)
        return []


def crawl_website(start_url, max_depth):
    """
    Crawl a website starting from the given URL up to max_depth.
    
    Args:
        start_url: Starting URL to crawl
        max_depth: Maximum depth to crawl
    """
    # Disable SSL verification
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    visited = set()
    queue = deque([(start_url, 0)])  # (url, depth)
    
    while queue:
        current_url, depth = queue.popleft()
        
        # Skip if already visited or depth exceeded
        if current_url in visited or depth > max_depth:
            continue
        
        visited.add(current_url)
        print(f"URL: {current_url}, Depth: {depth}")
        
        # Stop if max depth reached
        if depth >= max_depth:
            continue
        
        # Get links from the current URL
        links = get_links_from_url(current_url, ssl_context)
        
        for link in links:
            if link not in visited:
                queue.append((link, depth + 1))


def main():
    """Parse CLI arguments and start the crawler."""
    if len(sys.argv) < 3:
        print("Usage: python script.py <start_url> <max_depth>")
        print("Example: python script.py https://example.com 2")
        sys.exit(1)
    
    start_url = sys.argv[1]
    
    try:
        max_depth = int(sys.argv[2])
        if max_depth < 0:
            raise ValueError("Max depth must be non-negative")
    except ValueError as e:
        print(f"Error: Invalid max_depth. {e}")
        sys.exit(1)
    
    print(f"Starting crawl from {start_url} with max depth {max_depth}\n")
    crawl_website(start_url, max_depth)


if __name__ == "__main__":
    main()
