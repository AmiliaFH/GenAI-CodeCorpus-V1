#!/usr/bin/env python3
"""
Structured file logger with timestamps.
Writes log entries to 'app.log' with timestamp, level, and message.
Standard library only. Creates the file if missing.
"""

import logging
import os

LOG_FILE = "app.log"

def setup_logger(log_file: str = LOG_FILE) -> logging.Logger:
	logger = logging.getLogger("app_logger")
	logger.setLevel(logging.DEBUG)

	if not logger.handlers:
		log_dir = os.path.dirname(log_file)
		if log_dir:
			os.makedirs(log_dir, exist_ok=True)

		handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
		formatter = logging.Formatter(
			"%(asctime)s - %(levelname)s - %(message)s",
			datefmt="%Y-%m-%d %H:%M:%S",
		)
		handler.setFormatter(formatter)
		logger.addHandler(handler)

	return logger

def main() -> None:
	logger = setup_logger()

	# Demonstrate INFO, WARNING, ERROR entries
	logger.info("This is an INFO message")
	logger.warning("This is a WARNING message")
	logger.error("This is an ERROR message")

	print(f"Wrote demo log entries to {LOG_FILE}")


if __name__ == "__main__":
	main()

