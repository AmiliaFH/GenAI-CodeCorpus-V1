"""
Task: Structured file logger with timestamps.
Description: Write log entries to 'app.log' with timestamp, log level, and message.
Requirements:
	- Standard library only
	- Create file if missing
	- Demonstrate INFO, WARNING, ERROR entries
"""
import logging
import os

LOG_FILE = 'app.log'

def ensure_log_file(path: str) -> None:
	"""Create the log file (and parent dirs) if it doesn't exist."""
	parent = os.path.dirname(path)
	if parent and not os.path.exists(parent):
		os.makedirs(parent, exist_ok=True)
	# opening in append mode creates the file if missing
	open(path, 'a').close()


def setup_logger(path: str = LOG_FILE) -> None:
	"""Configure root logger to write structured entries to `path`."""
	ensure_log_file(path)
	logging.basicConfig(
		filename=path,
		level=logging.INFO,
		format='%(asctime)s %(levelname)s: %(message)s',
		datefmt='%Y-%m-%d %H:%M:%S'
	)


def demo_entries() -> None:
	"""Write example INFO, WARNING, and ERROR entries to the log."""
	logging.info('Application started')
	logging.warning('Low disk space simulated')
	logging.error('Unhandled exception simulated')


if __name__ == '__main__':
	setup_logger()
	demo_entries()
	print(f'Wrote INFO, WARNING, ERROR entries to {LOG_FILE}')

