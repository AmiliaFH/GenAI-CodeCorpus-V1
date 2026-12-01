#!/usr/bin/env python3

import argparse
import http.server
import os
import socketserver
from urllib.parse import unquote, urlparse


class FileRequestHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        parsed_path = urlparse(path)
        url_path = unquote(parsed_path.path)

        # Directly join the configured root directory with the URL path.
        return os.path.join(self.server.root_directory, url_path.lstrip("/"))

    def log_message(self, format, *args):
        print(f"Incoming request: {self.requestline}")


def main():
    parser = argparse.ArgumentParser(
        description="Simple HTTP file server."
    )
    parser.add_argument(
        "port",
        type=int,
        help="Port number to listen on"
    )
    parser.add_argument(
        "root_directory",
        help="Directory to serve"
    )
    args = parser.parse_args()

    root_directory = os.path.abspath(args.root_directory)

    if not os.path.isdir(root_directory):
        parser.error(f"Root directory does not exist: {root_directory}")

    handler = FileRequestHandler

    with socketserver.ThreadingTCPServer(("", args.port), handler) as server:
        server.root_directory = root_directory

        print(f"Serving files from: {root_directory}")
        print(f"HTTP server listening on port: {args.port}")

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()