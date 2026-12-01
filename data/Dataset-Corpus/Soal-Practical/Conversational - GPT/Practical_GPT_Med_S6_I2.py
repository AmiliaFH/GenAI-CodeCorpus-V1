#!/usr/bin/env python3

import os
import re
import sys


# Complex regex for extracting timestamp, log level, and message.
LOG_PATTERN = re.compile(
    r"^\s*"
    r"(?P<timestamp>"
    r"\d{4}-\d{2}-\d{2}"
    r"[T\s]"
    r"\d{2}:\d{2}:\d{2}"
    r"(?:[.,]\d{1,6})?"
    r"(?:Z|[+-]\d{2}:?\d{2})?"
    r")"
    r"\s*[\[\(]?"
    r"(?P<level>DEBUG|INFO|NOTICE|WARNING|WARN|ERROR|CRITICAL|FATAL)"
    r"[\]\)]?"
    r"\s*[-:]?\s*"
    r"(?P<message>.*)$",
    re.IGNORECASE,
)


def process_log_file(filepath, error_counts):
    """Process a single log file and update error counts by log level."""
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as file:
            for line_number, line in enumerate(file, start=1):
                match = LOG_PATTERN.match(line)

                if not match:
                    continue

                level = match.group("level").upper()
                message = match.group("message").strip()

                # Count only error-related log levels.
                if level in {"ERROR", "CRITICAL", "FATAL"}:
                    error_counts[level] += 1

                    # Extract common error patterns from the message.
                    patterns = re.findall(
                        r"\b(?:error|exception|failed|failure|fatal|"
                        r"timeout|connection\s+refused|permission\s+denied)\b",
                        message,
                        re.IGNORECASE,
                    )

                    if patterns:
                        error_counts["_PATTERNS_"] += len(patterns)

    except OSError as exc:
        print(f"Could not read '{filepath}': {exc}", file=sys.stderr)


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {os.path.basename(sys.argv[0])} <log_directory>")
        sys.exit(1)

    log_directory = sys.argv[1]

    if not os.path.isdir(log_directory):
        print(f"Error: '{log_directory}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    error_counts = {
        "ERROR": 0,
        "CRITICAL": 0,
        "FATAL": 0,
        "_PATTERNS_": 0,
    }

    log_files = [
        filename
        for filename in os.listdir(log_directory)
        if filename.lower().endswith(".log")
        and os.path.isfile(os.path.join(log_directory, filename))
    ]

    if not log_files:
        print("No .log files found in the specified directory.")
        return

    for filename in sorted(log_files):
        filepath = os.path.join(log_directory, filename)
        process_log_file(filepath, error_counts)

    total_errors = (
        error_counts["ERROR"]
        + error_counts["CRITICAL"]
        + error_counts["FATAL"]
    )

    print("Log Error Summary")
    print("=" * 40)
    print(f"Files processed : {len(log_files)}")
    print(f"ERROR           : {error_counts['ERROR']}")
    print(f"CRITICAL        : {error_counts['CRITICAL']}")
    print(f"FATAL           : {error_counts['FATAL']}")
    print("-" * 40)
    print(f"Total errors    : {total_errors}")
    print(f"Error patterns  : {error_counts['_PATTERNS_']}")


if __name__ == "__main__":
    main()