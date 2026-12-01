import http.server
import socketserver
import os
import sys


class FileServerHandler(http.server.SimpleHTTPRequestHandler):
	root_dir = os.curdir

	def translate_path(self, path):
		return os.path.join(self.root_dir, path.lstrip("/"))

	def log_message(self, format_string, *args):
		sys.stderr.write(
			"%s - - [%s] %s\n"
			% (self.client_address[0], self.log_date_time_string(), format_string % args)
		)


def main():
	if len(sys.argv) != 3:
		print(f"Usage: {os.path.basename(sys.argv[0])} PORT ROOT_DIR", file=sys.stderr)
		return 2

	port = int(sys.argv[1])
	root_dir = os.path.abspath(sys.argv[2])
	FileServerHandler.root_dir = root_dir

	with socketserver.TCPServer(("", port), FileServerHandler) as server:
		print(f"Serving {root_dir} on port {port}")
		server.serve_forever()


if __name__ == "__main__":
	sys.exit(main())
