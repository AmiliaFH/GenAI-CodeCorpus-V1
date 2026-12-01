#!/usr/bin/env python3

import argparse
import http.server
import os
import socketserver
from urllib.parse import unquote


class FileServerHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        print(f"Incoming request: {self.command} {self.path}")

        url_path = unquote(self.path.split("?", 1)[0])
        relative_path = url_path.lstrip("/")
        file_path = os.path.join(self.server.root_dir, relative_path)

        if os.path.isdir(file_path):
            self.path = url_path
            return http.server.SimpleHTTPRequestHandler.do_GET(self)

        if os.path.isfile(file_path):
            try:
                self.send_response(200)
                self.send_header(
                    "Content-type",
                    self.guess_type(file_path)
                )
                self.send_header(
                    "Content-Length",
                    str(os.path.getsize(file_path))
                )
                self.end_headers()

                with open(file_path, "rb") as file:
                    self.wfile.write(file.read())
            except OSError as exc:
                self.send_error(500, f"Server error: {exc}")
            return

        self.send_error(404, "File or directory not found")

    def translate_path(self, path):
        url_path = unquote(path.split("?", 1)[0])
        relative_path = url_path.lstrip("/")
        return os.path.join(self.server.root_dir, relative_path)

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


class ThreadingFileServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True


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
        "root",
        help="Root directory to serve"
    )

    args = parser.parse_args()

    root_dir = os.path.abspath(args.root)

    if not os.path.isdir(root_dir):
        parser.error(f"Root directory does not exist: {root_dir}")

    with ThreadingFileServer(("", args.port), FileServerHandler) as server:
        server.root_dir = root_dir

        print(f"Serving files from: {root_dir}")
        print(f"Server listening on port: {args.port}")
        print("Press Ctrl+C to stop the server.")

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()