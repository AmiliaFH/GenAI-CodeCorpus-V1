"""
Structured file logger with timestamps.

Writes structured log entries to 'app.log' with timestamp, log level, and message.
Requirements satisfied:
    - Standard library only
    - Creates `app.log` if missing
    - Demonstrates INFO, WARNING, ERROR entries
"""

import logging
import os
from typing import Optional

LOG_FILE = "app.log"


def ensure_log_file(path: str = LOG_FILE) -> str:
    """Ensure the log file exists. Creates parent directories if necessary."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    # opening in append mode creates the file if it doesn't exist
    with open(path, "a"):
        pass
    return path


def get_file_logger(name: str = __name__, level: int = logging.INFO, path: str = LOG_FILE) -> logging.Logger:
    """Configure and return a file logger writing structured entries to `path`.

    Format: YYYY-MM-DD HH:MM:SS LEVEL Message
    """
    ensure_log_file(path)

    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Avoid attaching duplicate FileHandlers to the same logger
    abs_path = os.path.abspath(path)
    for h in list(logger.handlers):
        if isinstance(h, logging.FileHandler) and os.path.abspath(getattr(h, "baseFilename", "")) == abs_path:
            return logger

    fh = logging.FileHandler(path)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger


def main(log_path: Optional[str] = None) -> None:
    """Demonstrate writing INFO, WARNING, and ERROR entries to the log file."""
    path = log_path or LOG_FILE
    logger = get_file_logger(path=path)

    logger.info("This is an INFO entry")
    logger.warning("This is a WARNING entry")
    logger.error("This is an ERROR entry")

    print(f"Wrote INFO, WARNING, ERROR entries to {path}")


if __name__ == "__main__":
    main()
