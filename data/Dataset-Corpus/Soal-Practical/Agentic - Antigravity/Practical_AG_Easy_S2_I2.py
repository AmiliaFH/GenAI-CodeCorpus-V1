"""
Structured logging utility for Python 3.11.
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
    Configure and return a logger that writes structured entries to
    both *app.log* (all levels) and the console (WARNING and above).

    The log file is created automatically if it does not exist;
    existing content is preserved (mode='a').
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)          # capture everything at root level

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    # ── File handler ─────────────────────────────────────────────────────────
    # 'a' mode creates the file when it is missing and appends on subsequent runs.
    file_handler = logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)    # write all levels to file
    file_handler.setFormatter(formatter)

    # ── Console handler ───────────────────────────────────────────────────────
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.WARNING)   # only warnings+ to terminal
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def run_demo(logger: logging.Logger) -> None:
    """Emit one entry at each of the three required levels."""
    logger.info("Application started — structured logging is active")
    logger.warning("Configuration value 'timeout' not set; using default of 30 s")
    logger.error("Failed to connect to database: connection refused on port 5432")


def main() -> None:
    logger = build_logger()
    print(f"Logging to: {LOG_FILE.resolve()}\n")
    run_demo(logger)
    print(f"\nDone. Open '{LOG_FILE}' to inspect the full log.")


if __name__ == "__main__":
    main()
