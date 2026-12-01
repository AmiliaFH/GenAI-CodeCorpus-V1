import re
import os
import sys
from collections import defaultdict

LOG_PATTERN = re.compile(
    r"""
    ^
    (?P<timestamp>
        \d{4}-\d{2}-\d{2}
        (?:[T\s]\d{2}:\d{2}:\d{2}(?:[.,]\d{1,6})?(?:Z)?)
    )
    \s+
    (?:\[[^\]]+\]\s+)?
    (?:(?:\[(?P<level>TRACE|DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL|FATAL)\])|
       (?P<level_plain>TRACE|DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL|FATAL))
    (?:\s*[:\-]\s*|\s+)
    (?P<message>.+)
    $
    """,
    re.IGNORECASE | re.VERBOSE,
)

LEVEL_ORDER = [
    "TRACE",
    "DEBUG",
    "INFO",
    "WARN",
    "WARNING",
    "ERROR",
    "CRITICAL",
    "FATAL",
]


def parse_log_directory(log_dir):
    summary = defaultdict(int)
    processed = 0

    for root, _, files in os.walk(log_dir):
        for file_name in sorted(files):
            if not file_name.lower().endswith(".log"):
                continue

            file_path = os.path.join(root, file_name)
            with open(file_path, "r", encoding="utf-8", errors="replace") as handle:
                for raw_line in handle:
                    line = raw_line.strip()
                    match = LOG_PATTERN.match(line)
                    if not match:
                        continue

                    level = (match.group("level") or match.group("level_plain") or "UNKNOWN").upper()
                    summary[level] += 1
                    processed += 1

    return processed, summary


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {os.path.basename(sys.argv[0])} <log_directory>")
        sys.exit(1)

    log_dir = sys.argv[1]
    if not os.path.isdir(log_dir):
        print(f"Error: directory not found: {log_dir}")
        sys.exit(1)

    processed, summary = parse_log_directory(log_dir)

    if processed == 0:
        print(f"No valid log entries found in {log_dir}")
        return

    print(f"Processed {processed} entries from {log_dir}")
    print("Per-level summary:")

    for level in LEVEL_ORDER:
        if level in summary:
            print(f"{level}: {summary[level]}")

    for level in sorted(summary):
        if level not in LEVEL_ORDER:
            print(f"{level}: {summary[level]}")


if __name__ == "__main__":
    main()
