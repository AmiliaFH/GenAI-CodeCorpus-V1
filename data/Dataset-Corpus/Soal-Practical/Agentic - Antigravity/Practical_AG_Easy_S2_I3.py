"""
Structured logging utility — Python 3.11
Writes timestamped, levelled log entries to 'app.log'.
Uses only the Python standard library.
"""

import logging
import sys
from pathlib import Path

LOG_FILE = Path("app.log")
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(message)s"
DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"


def build_logger(name: str = "app") -> logging.Logger:
    """
    Configure and return a logger that writes structured entries to both
    'app.log' (file, append mode) and stdout (console).

    The log file is created automatically if it does not exist.
    """
    logger = logging.getLogger(name)

    # Guard against adding duplicate handlers if this function is called more
    # than once inside the same interpreter session.
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)  # master gate — handlers filter further

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    # ── File handler ──────────────────────────────────────────────────────────
    # 'a' mode creates the file when it does not exist; encoding is explicit
    # so the file is always UTF-8 regardless of the platform default.
    file_handler = logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # ── Console handler ───────────────────────────────────────────────────────
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def demonstrate(logger: logging.Logger) -> None:
    """Emit one entry at each of the three primary levels."""
    logger.info("Application started — structured logging is active")
    logger.warning("Disk usage is above 80 %% — consider freeing space")
    logger.error("Failed to connect to database — retrying in 5 s")


if __name__ == "__main__":
    log = build_logger()
    demonstrate(log)

    log_path = LOG_FILE.resolve()
    print(f"\nLog file → {log_path}")
    print("-" * 60)
    print(log_path.read_text(encoding="utf-8"), end="")
