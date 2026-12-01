#!/usr/bin/env python3.11
"""Simple HTTP file server that serves a local directory."""

import argparse
import http.server
import os
import socketserver
from pathlib import Path


def make_handler(root_dir: Path) -> type:
    """Return a request handler class bound to the given root directory."""

    class FileHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self._serve()

        def do_HEAD(self) -> None:
            self._serve(head_only=True)

        def _serve(self, head_only: bool = False) -> None:
            # Strip leading slash and resolve the path under root_dir
            relative = self.path.lstrip("/")
            target = root_dir / relative

            # Guard against path traversal
            try:
                target = target.resolve()
                target.relative_to(root_dir.resolve())
            except ValueError:
                self._respond_error(403, "Forbidden")
                return

            if not target.exists():
                self._respond_error(404, "Not Found")
                return

            if target.is_dir():
                self._serve_directory(target, head_only)
            else:
                self._serve_file(target, head_only)

        def _serve_directory(self, path: Path, head_only: bool) -> None:
            # Look for an index.html first
            index = path / "index.html"
            if index.is_file():
                self._serve_file(index, head_only)
                return

            # Generate a simple directory listing
            try:
                entries = sorted(path.iterdir(), key=lambda e: (e.is_file(), e.name))
            except PermissionError:
                self._respond_error(403, "Forbidden")
                return

            display_path = self.path or "/"
            rows = []
            if display_path != "/":
                parent = str(Path(display_path).parent)
                rows.append(f'<li><a href="{parent}">../</a></li>')
            for entry in entries:
                suffix = "/" if entry.is_dir() else ""
                href = (display_path.rstrip("/") + "/" + entry.name).replace("//", "/")
                rows.append(f'<li><a href="{href}">{entry.name}{suffix}</a></li>')

            body = (
                f"<!DOCTYPE html><html><head>"
                f"<meta charset='utf-8'>"
                f"<title>Index of {display_path}</title></head><body>"
                f"<h1>Index of {display_path}</h1><ul>"
                + "\n".join(rows)
                + "</ul></body></html>"
            )
            encoded = body.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            if not head_only:
                self.wfile.write(encoded)

        def _serve_file(self, path: Path, head_only: bool) -> None:
            import mimetypes

            mime, _ = mimetypes.guess_type(str(path))
            mime = mime or "application/octet-stream"
            size = path.stat().st_size

            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(size))
            self.end_headers()
            if not head_only:
                with path.open("rb") as f:
                    while chunk := f.read(65536):
                        self.wfile.write(chunk)

        def _respond_error(self, code: int, message: str) -> None:
            body = f"<h1>{code} {message}</h1>".encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt: str, *args) -> None:
            # Print each request to stdout
            print(f"{self.address_string()} - [{self.log_date_time_string()}] {fmt % args}")

    return FileHandler


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve a local directory over HTTP.")
    parser.add_argument("port", type=int, help="Port number to listen on")
    parser.add_argument("root", type=str, help="Root directory to serve")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root_dir = Path(args.root).resolve()

    if not root_dir.is_dir():
        raise SystemExit(f"Error: '{root_dir}' is not a directory or does not exist.")

    handler = make_handler(root_dir)

    with socketserver.TCPServer(("", args.port), handler) as httpd:
        httpd.allow_reuse_address = True
        print(f"Serving '{root_dir}' on http://0.0.0.0:{args.port}")
        print("Press Ctrl+C to stop.\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down.")


if __name__ == "__main__":
    main()
