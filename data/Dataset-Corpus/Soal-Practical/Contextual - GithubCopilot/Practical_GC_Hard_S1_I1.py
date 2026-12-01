import urllib.request
import urllib.error
import ssl
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from collections import deque
import sys


class LinkExtractor(HTMLParser):
    """Parser to extract links from HTML content."""
    
    def __init__(self, base_url):
        super().__init__()
        self.links = []
        self.base_url = base_url
    
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            for attr, value in attrs:
                if attr == 'href' and value:
                    # Convert relative URLs to absolute
                    absolute_url = urljoin(self.base_url, value)
                    # Only add if it's a valid http/https link
                    if absolute_url.startswith(('http://', 'https://')):
                        self.links.append(absolute_url)


def get_domain(url):
    """Extract domain from URL."""
    return urlparse(url).netloc


def crawl(start_url, max_depth):
    """Crawl links from start_url up to max_depth."""
    # Disable SSL verification
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    visited = set()
    queue = deque([(start_url, 0)])  # (url, depth)
    start_domain = get_domain(start_url)
    
    while queue:
        current_url, depth = queue.popleft()
        
        # Skip if already visited or depth exceeded
        if current_url in visited or depth > max_depth:
            continue
        
        visited.add(current_url)
        print(f"{current_url} - Depth: {depth}")
        
        # Don't fetch if we've reached max depth
        if depth >= max_depth:
            continue
        
        try:
            # Fetch the URL
            request = urllib.request.Request(current_url)
            request.add_header('User-Agent', 'Mozilla/5.0')
            
            with urllib.request.urlopen(request, context=ssl_context, timeout=5) as response:
                content_type = response.headers.get('Content-Type', '')
                
                # Only parse HTML content
                if 'text/html' in content_type:
                    html_content = response.read().decode('utf-8', errors='ignore')
                    
                    # Extract links
                    extractor = LinkExtractor(current_url)
                    extractor.feed(html_content)
                    
                    # Add new links to queue (same domain only)
                    for link in extractor.links:
                        if link not in visited and get_domain(link) == start_domain:
                            queue.append((link, depth + 1))
        
        except urllib.error.URLError as e:
            print(f"Error fetching {current_url}: {e}", file=sys.stderr)
        except Exception as e:
            print(f"Error processing {current_url}: {e}", file=sys.stderr)


def main():
    if len(sys.argv) != 3:
        print("Usage: python script.py <start_url> <max_depth>")
        sys.exit(1)
    
    start_url = sys.argv[1]
    
    try:
        max_depth = int(sys.argv[2])
        if max_depth < 0:
            raise ValueError("Max depth must be non-negative")
    except ValueError as e:
        print(f"Error: Invalid max_depth. {e}")
        sys.exit(1)
    
    # Ensure URL starts with protocol
    if not start_url.startswith(('http://', 'https://')):
        start_url = 'https://' + start_url
    
    crawl(start_url, max_depth)


if __name__ == "__main__":
    main()
