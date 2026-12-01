#!/usr/bin/env python3.11
"""
Simple HTTP file server that serves a local directory.

Usage:
    python file_server.py <port> <root_dir>

Example:
    python file_server.py 8080 /path/to/serve
"""

import argparse
import http.server
import os
import socketserver
import sys
from pathlib import Path


class FileRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Custom request handler that serves from a specified root directory."""

    root_dir: str = ""  # Set at class level before use

    def translate_path(self, path: str) -> str:
        """Construct the filesystem path by joining root_dir with the URL path."""
        # Strip query string and fragment, then decode percent-encoding
        path = path.split("?", 1)[0].split("#", 1)[0]
        # Normalize path separators and collapse redundant components
        path = os.path.normpath(path)
        # Strip the leading slash so os.path.join works correctly
        path = path.lstrip("/")
        return os.path.join(self.root_dir, path)

    def log_message(self, format: str, *args: object) -> None:
        """Print each incoming request to stdout."""
        print(
            f"[{self.log_date_time_string()}] {self.address_string()} - "
            + (format % args),
            flush=True,
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Serve files from a local directory over HTTP."
    )
    parser.add_argument("port", type=int, help="TCP port to listen on")
    parser.add_argument("root_dir", help="Root directory to serve files from")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    root = Path(args.root_dir).resolve()
    if not root.is_dir():
        print(f"Error: '{root}' is not a directory or does not exist.", file=sys.stderr)
        sys.exit(1)

    # Bind the root directory to the handler class
    FileRequestHandler.root_dir = str(root)

    with socketserver.TCPServer(("", args.port), FileRequestHandler) as httpd:
        httpd.allow_reuse_address = True
        print(f"Serving '{root}' on http://0.0.0.0:{args.port}")
        print("Press Ctrl+C to stop.\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()
