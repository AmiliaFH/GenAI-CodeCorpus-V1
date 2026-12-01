#!/usr/bin/env python3

import re
import os
import subprocess
import sys


# Complex nested regex for detecting CRITICAL and ERROR log patterns.
LOG_PATTERN = re.compile(
    r"""
    ^
    (?:
        (?P<critical>
            .*?
            (?:
                \bCRITICAL\b
                |
                \bFATAL\b
            )
            (?:
                .*?
                (?:
                    \b(?:exception|failure|panic|shutdown)\b
                    |
                    \[[^\]]+\]
                )
            )?
            .*$
        )
        |
        (?P<error>
            .*?
            (?:
                \bERROR\b
                |
                \bERR\b
            )
            (?:
                .*?
                (?:
                    \b(?:exception|failed|failure|timeout)\b
                    |
                    \([^)]+\)
                )
            )?
            .*$
        )
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)


def monitor_logs(log_directory):
    matches_by_severity = {
        "CRITICAL": [],
        "ERROR": [],
    }

    if not os.path.isdir(log_directory):
        raise ValueError(f"Not a directory: {log_directory}")

    log_files = sorted(
        os.path.join(log_directory, filename)
        for filename in os.listdir(log_directory)
        if filename.endswith(".log")
        and os.path.isfile(os.path.join(log_directory, filename))
    )

    for log_file in log_files:
        try:
            with open(log_file, "r", encoding="utf-8", errors="replace") as file:
                for line_number, raw_line in enumerate(file, start=1):
                    line = raw_line.rstrip("\r\n")
                    match = LOG_PATTERN.search(line)

                    if not match:
                        continue

                    severity = "CRITICAL" if match.group("critical") else "ERROR"

                    entry = {
                        "file": log_file,
                        "line": line_number,
                        "message": line,
                    }

                    matches_by_severity[severity].append(entry)

                    if severity == "CRITICAL":
                        # The matched line is passed as a safely quoted argument
                        # while still executing the alert command through a shell.
                        alert_command = (
                            "printf '%s\\n' 'CRITICAL ALERT: %s'"
                            % (line.replace("'", "'\"'\"'"), line.replace("'", "'\"'\"'"))
                        )

                        subprocess.run(
                            alert_command,
                            shell=True,
                            check=False,
                        )

        except OSError as exc:
            print(
                f"Warning: could not read {log_file}: {exc}",
                file=sys.stderr,
            )

    return matches_by_severity


def print_report(matches_by_severity):
    print("\n" + "=" * 70)
    print("FINAL AGGREGATED LOG REPORT")
    print("=" * 70)

    for severity in ("CRITICAL", "ERROR"):
        entries = matches_by_severity[severity]

        print(f"\n{severity}: {len(entries)} match(es)")

        if not entries:
            print("  No matches found.")
            continue

        for entry in entries:
            print(f"  [{entry['file']}:{entry['line']}]")
            print(f"    {entry['message']}")

    total = sum(len(entries) for entries in matches_by_severity.values())

    print("\n" + "-" * 70)
    print(f"Total matches: {total}")
    print(f"Critical matches: {len(matches_by_severity['CRITICAL'])}")
    print(f"Error matches: {len(matches_by_severity['ERROR'])}")
    print("=" * 70)


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <log_directory>", file=sys.stderr)
        sys.exit(2)

    log_directory = sys.argv[1]

    try:
        results = monitor_logs(log_directory)
        print_report(results)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()