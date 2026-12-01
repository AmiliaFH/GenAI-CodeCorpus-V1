#!/usr/bin/env python3

import os
import re
import sys


LOG_PATTERN = re.compile(
    r"^\s*"
    r"(?P<timestamp>"
    r"\d{4}-\d{2}-\d{2}"
    r"(?:[T\s])"
    r"\d{2}:\d{2}:\d{2}"
    r"(?:[.,]\d{1,6})?"
    r"(?:\s*(?:Z|[+-]\d{2}:?\d{2}))?"
    r")"
    r"\s*[-|]?\s*"
    r"\[?(?P<level>TRACE|DEBUG|INFO|NOTICE|WARN|WARNING|ERROR|CRITICAL|FATAL)\]?"
    r"\s*[-|:]?\s*"
    r"(?P<message>.*)"
    r"$",
    re.IGNORECASE,
)


def process_log_file(file_path, error_counts):
    """Process one log file and update log-level counts."""
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as file:
            for line_number, line in enumerate(file, start=1):
                match = LOG_PATTERN.match(line)

                if not match:
                    continue

                level = match.group("level").upper()
                message = match.group("message").strip()

                error_counts[level] = error_counts.get(level, 0) + 1

    except OSError as exc:
        print(f"Error reading '{file_path}': {exc}", file=sys.stderr)


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {os.path.basename(sys.argv[0])} <directory_path>")
        sys.exit(1)

    directory = sys.argv[1]

    if not os.path.isdir(directory):
        print(f"Error: '{directory}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    error_counts = {}
    log_files = [
        os.path.join(directory, filename)
        for filename in os.listdir(directory)
        if filename.lower().endswith(".log")
        and os.path.isfile(os.path.join(directory, filename))
    ]

    if not log_files:
        print("No .log files found in the specified directory.")
        return

    for file_path in sorted(log_files):
        process_log_file(file_path, error_counts)

    print("\nLog Level Summary")
    print("=================")

    for level in sorted(error_counts):
        print(f"{level}: {error_counts[level]}")

    print(f"\nFiles processed: {len(log_files)}")


if __name__ == "__main__":
    main()