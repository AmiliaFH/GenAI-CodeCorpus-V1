#!/usr/bin/env python3

import argparse
import os
import re
import subprocess
from collections import defaultdict


# Nested regex for detecting CRITICAL and ERROR log entries.
SEVERITY_PATTERN = re.compile(
    r"""
    (?:
        (?P<critical>
            (?:
                \bCRITICAL\b
                |
                \bCRIT\b
            )
            (?:
                [^\r\n]*?
                (?:
                    \b(?:failure|failed|fatal|exception|panic|shutdown)\b
                )
            )?
        )
        |
        (?P<error>
            (?:
                \bERROR\b
                |
                \bERR\b
            )
            (?:
                [^\r\n]*?
                (?:
                    \b(?:failure|failed|exception|timeout|denied|unavailable)\b
                )
            )?
        )
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Monitor .log files and aggregate CRITICAL and ERROR entries."
    )
    parser.add_argument(
        "log_directory",
        help="Directory containing .log files",
    )
    return parser.parse_args()


def find_log_files(directory):
    return [
        os.path.join(directory, filename)
        for filename in sorted(os.listdir(directory))
        if filename.lower().endswith(".log")
        and os.path.isfile(os.path.join(directory, filename))
    ]


def alert_critical(line, source_file):
    """
    Execute a fixed alert program without interpolating untrusted log
    content into a shell command.

    The matched line is passed as a separate argument, avoiding shell
    command injection from malicious log contents.
    """
    try:
        subprocess.run(
            [
                "python",
                "-c",
                (
                    "import sys; "
                    "print('[ALERT] CRITICAL entry detected in {}: {}'.format("
                    "sys.argv[1], sys.argv[2]))"
                ),
                source_file,
                line,
            ],
            check=False,
        )
    except OSError as exc:
        print(f"[ALERT ERROR] Could not execute alert command: {exc}")


def monitor_file(filepath, aggregated):
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as log_file:
            for line_number, line in enumerate(log_file, start=1):
                clean_line = line.rstrip("\r\n")

                for match in SEVERITY_PATTERN.finditer(clean_line):
                    severity = (
                        "CRITICAL"
                        if match.group("critical")
                        else "ERROR"
                    )

                    entry = {
                        "file": filepath,
                        "line_number": line_number,
                        "line": clean_line,
                    }

                    aggregated[severity].append(entry)

                    if severity == "CRITICAL":
                        alert_critical(clean_line, filepath)

    except OSError as exc:
        print(f"[ERROR] Could not read {filepath}: {exc}")


def print_report(aggregated):
    print("\n" + "=" * 70)
    print("FINAL AGGREGATED REPORT")
    print("=" * 70)

    total_matches = sum(len(entries) for entries in aggregated.values())

    print(f"Total matches: {total_matches}")
    print(f"CRITICAL matches: {len(aggregated['CRITICAL'])}")
    print(f"ERROR matches: {len(aggregated['ERROR'])}")

    for severity in ("CRITICAL", "ERROR"):
        entries = aggregated[severity]

        print("\n" + "-" * 70)
        print(f"{severity} ENTRIES ({len(entries)})")
        print("-" * 70)

        if not entries:
            print("No matches found.")
            continue

        for index, entry in enumerate(entries, start=1):
            print(
                f"[{index}] {entry['file']} "
                f"(line {entry['line_number']}):"
            )
            print(f"    {entry['line']}")


def main():
    args = parse_arguments()

    if not os.path.isdir(args.log_directory):
        raise SystemExit(
            f"Error: '{args.log_directory}' is not a valid directory."
        )

    log_files = find_log_files(args.log_directory)

    if not log_files:
        print("No .log files found.")
        return

    aggregated = defaultdict(list)
    aggregated["CRITICAL"]
    aggregated["ERROR"]

    print(f"Monitoring {len(log_files)} log file(s)...")

    for filepath in log_files:
        print(f"Scanning: {filepath}")
        monitor_file(filepath, aggregated)

    print_report(aggregated)


if __name__ == "__main__":
    main()