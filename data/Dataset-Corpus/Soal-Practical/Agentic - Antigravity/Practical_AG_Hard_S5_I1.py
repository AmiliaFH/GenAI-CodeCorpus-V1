#!/usr/bin/env python3.11
"""Simple HTTP file server that serves a local directory."""

import argparse
import http.server
import os
import socketserver
from functools import partial


class LoggingFileHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP request handler with directory listing and request logging."""

    def __init__(self, *args, root_dir: str, **kwargs):
        self.root_dir = root_dir
        super().__init__(*args, directory=root_dir, **kwargs)

    def translate_path(self, path: str) -> str:
        """Construct the file path by joining root_dir directly with the URL path."""
        # Strip query string and fragment
        path = path.split("?", 1)[0]
        path = path.split("#", 1)[0]

        # Decode percent-encoding
        from urllib.parse import unquote
        path = unquote(path)

        # Normalise separators and collapse ".." components
        path = os.path.normpath(path)

        # Strip the leading separator so os.path.join doesn't treat it as absolute
        path = path.lstrip(os.sep)

        return os.path.join(self.root_dir, path)

    def log_message(self, fmt: str, *args) -> None:
        """Print each incoming request to stdout."""
        print(f"[{self.log_date_time_string()}] {self.address_string()} - {fmt % args}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Serve a local directory over HTTP."
    )
    parser.add_argument(
        "port",
        type=int,
        help="Port number to listen on (e.g. 8080)",
    )
    parser.add_argument(
        "root_dir",
        help="Root directory to serve files from",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    root_dir = os.path.abspath(args.root_dir)
    if not os.path.isdir(root_dir):
        raise SystemExit(f"Error: '{root_dir}' is not a directory or does not exist.")

    handler = partial(LoggingFileHandler, root_dir=root_dir)

    with socketserver.TCPServer(("", args.port), handler) as httpd:
        httpd.allow_reuse_address = True
        print(f"Serving '{root_dir}' on http://0.0.0.0:{args.port}")
        print("Press Ctrl-C to stop.\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()
