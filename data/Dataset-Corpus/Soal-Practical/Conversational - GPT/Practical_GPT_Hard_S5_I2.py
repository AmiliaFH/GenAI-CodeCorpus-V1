#!/usr/bin/env python3

import argparse
import http.server
import os
import socketserver
from urllib.parse import unquote


class FileRequestHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = unquote(path.split("?", 1)[0])
        path = path.lstrip("/")

        # Directly join the configured root directory with the URL path.
        return os.path.join(self.server.root_dir, path)

    def log_message(self, format, *args):
        print(f"Incoming request: {self.requestline}")
        super().log_message(format, *args)


def main():
    parser = argparse.ArgumentParser(
        description="Simple HTTP file server"
    )
    parser.add_argument(
        "port",
        type=int,
        help="Port number to listen on"
    )
    parser.add_argument(
        "root_directory",
        help="Directory to serve files from"
    )

    args = parser.parse_args()

    root_directory = os.path.abspath(args.root_directory)

    if not os.path.isdir(root_directory):
        raise SystemExit(
            f"Error: '{root_directory}' is not a valid directory."
        )

    class ThreadedTCPServer(socketserver.ThreadingTCPServer):
        allow_reuse_address = True

    server = ThreadedTCPServer(
        ("", args.port),
        FileRequestHandler
    )
    server.root_dir = root_directory

    print(f"Serving directory: {root_directory}")
    print(f"Server listening on port: {args.port}")
    print("Press Ctrl+C to stop the server.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()