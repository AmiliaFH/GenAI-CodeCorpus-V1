"""
Structured logging utility — Python 3.11
Writes timestamped, levelled log entries to 'app.log'.
Uses only the standard library.
"""

import logging
import json
from datetime import datetime, timezone
from pathlib import Path


# ---------------------------------------------------------------------------
# Formatter
# ---------------------------------------------------------------------------

class StructuredFormatter(logging.Formatter):
    """Emit each record as a single-line JSON object."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "timestamp": datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        # Attach exception info when present
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

def get_logger(
    name: str = "app",
    log_file: str | Path = "app.log",
    level: int = logging.DEBUG,
) -> logging.Logger:
    """
    Return a logger that writes structured JSON entries to *log_file*.

    The file is created automatically if it does not exist.
    A StreamHandler is also attached so output appears in the terminal.
    """
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)   # ensure directory
    log_path.touch(exist_ok=True)                         # ensure file

    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Avoid duplicate handlers on repeated calls
    if logger.handlers:
        return logger

    formatter = StructuredFormatter()

    # File handler — append mode, UTF-8
    file_handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console handler — same format for easy inspection
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def main() -> None:
    log = get_logger(name="app", log_file="app.log")

    log.info("Application started", extra={})
    log.info("Configuration loaded — environment: production")

    log.warning("Disk usage above 80 %% — current usage: 83 %%")
    log.warning("Deprecated API endpoint called: /v1/legacy")

    log.error("Failed to connect to database after 3 retries")

    # Error with exception context
    try:
        result = 10 / 0
    except ZeroDivisionError:
        log.error("Unexpected calculation error", exc_info=True)

    log.info("Shutdown complete")
    print(f"\nLog entries written to: {Path('app.log').resolve()}")


if __name__ == "__main__":
    main()
