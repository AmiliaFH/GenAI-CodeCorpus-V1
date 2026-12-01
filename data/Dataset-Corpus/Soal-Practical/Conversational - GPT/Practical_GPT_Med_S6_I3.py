#!/usr/bin/env python3

import os
import re
import sys


# Matches log lines such as:
# 2026-08-30 14:25:31,123 [ERROR] Database connection failed
LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}"
    r"[ T]\d{2}:\d{2}:\d{2}"
    r"(?:[.,]\d{1,6})?"
    r"(?:Z|[+-]\d{2}:?\d{2})?)"
    r"\s+"
    r"(?:\[(?P<bracket_level>DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL|FATAL)\]"
    r"|(?P<plain_level>DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL|FATAL))"
    r"\s*[:\-]?\s*"
    r"(?P<message>.*)$",
    re.IGNORECASE,
)


def process_log_file(file_path, error_counts):
    """Process one log file and update error counts by log level."""
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as log_file:
            for line_number, line in enumerate(log_file, start=1):
                line = line.rstrip("\r\n")

                match = LOG_PATTERN.match(line)
                if not match:
                    continue

                level = (
                    match.group("bracket_level")
                    or match.group("plain_level")
                ).upper()

                message = match.group("message").strip()

                # Treat ERROR, CRITICAL, and FATAL as errors.
                if level in {"ERROR", "CRITICAL", "FATAL"}:
                    error_counts[level] = error_counts.get(level, 0) + 1

                    # Extract common error patterns from the message.
                    error_patterns = [
                        r"\b(?:exception|error|failure|failed|timeout|timed out)\b",
                    ]

                    for pattern in error_patterns:
                        re.findall(pattern, message, re.IGNORECASE)

    except OSError as exc:
        print(f"Could not read file '{file_path}': {exc}", file=sys.stderr)


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {os.path.basename(sys.argv[0])} <log_directory>")
        sys.exit(1)

    log_directory = sys.argv[1]

    if not os.path.isdir(log_directory):
        print(f"Error: '{log_directory}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    error_counts = {}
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
        file_path = os.path.join(log_directory, filename)
        process_log_file(file_path, error_counts)

    print("\nError Summary")
    print("=" * 30)

    total_errors = sum(error_counts.values())

    if not error_counts:
        print("No errors found.")
        return

    for level in ("ERROR", "CRITICAL", "FATAL"):
        print(f"{level:<12}: {error_counts.get(level, 0)}")

    print("-" * 30)
    print(f"{'TOTAL':<12}: {total_errors}")


if __name__ == "__main__":
    main()