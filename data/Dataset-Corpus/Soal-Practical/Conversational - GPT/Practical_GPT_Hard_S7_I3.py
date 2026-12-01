#!/usr/bin/env python3

import argparse
import os
import re
import subprocess
from collections import defaultdict


# Complex nested regex for detecting CRITICAL and ERROR log entries.
LOG_PATTERN = re.compile(
    r"""
    (?P<severity>
        (?:
            CRITICAL
            |
            ERROR
        )
    )
    (?:
        \s*[:\-]?\s*
        (?:
            \[
                (?P<context>[^\]]+)
            \]
            \s*
        )?
        (?P<message>
            (?:
                (?!\b(?:CRITICAL|ERROR)\b).
            )*
        )
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)


def find_log_files(directory):
    """Return all .log files in the specified directory."""
    if not os.path.isdir(directory):
        raise ValueError(f"Not a directory: {directory}")

    return sorted(
        os.path.join(directory, filename)
        for filename in os.listdir(directory)
        if filename.lower().endswith(".log")
        and os.path.isfile(os.path.join(directory, filename))
    )


def scan_file(filepath):
    """Scan one log file and return detected matches."""
    matches = []

    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as log_file:
            for line_number, line in enumerate(log_file, start=1):
                match = LOG_PATTERN.search(line)

                if match:
                    severity = match.group("severity").upper()

                    matches.append(
                        {
                            "severity": severity,
                            "file": filepath,
                            "line_number": line_number,
                            "line": line.rstrip("\n"),
                        }
                    )
    except OSError as exc:
        print(f"Could not read {filepath}: {exc}")

    return matches


def trigger_alert(matched_line):
    """
    Trigger a shell alert for a CRITICAL match.

    The matched line is safely shell-quoted before interpolation so that
    log content cannot become additional shell syntax.
    """
    import shlex

    safe_line = shlex.quote(matched_line)
    alert_command = f"printf '%s\\n' {safe_line}"

    try:
        subprocess.run(
            alert_command,
            shell=True,
            check=False,
        )
    except OSError as exc:
        print(f"Alert command failed: {exc}")


def print_report(matches):
    """Print an aggregated report grouped by severity."""
    aggregated = defaultdict(list)

    for match in matches:
        aggregated[match["severity"]].append(match)

    print("\n" + "=" * 70)
    print("AGGREGATED LOG REPORT")
    print("=" * 70)

    if not matches:
        print("No CRITICAL or ERROR matches found.")
        return

    for severity in ("CRITICAL", "ERROR"):
        severity_matches = aggregated.get(severity, [])

        print(f"\n{severity}: {len(severity_matches)} match(es)")
        print("-" * 70)

        for match in severity_matches:
            print(
                f"[{severity}] "
                f"{match['file']}:{match['line_number']} "
                f"- {match['line']}"
            )

    other_severities = sorted(
        severity
        for severity in aggregated
        if severity not in {"CRITICAL", "ERROR"}
    )

    for severity in other_severities:
        print(f"\n{severity}: {len(aggregated[severity])} match(es)")

    print("\n" + "=" * 70)
    print(f"TOTAL MATCHES: {len(matches)}")
    print(f"CRITICAL: {len(aggregated.get('CRITICAL', []))}")
    print(f"ERROR:    {len(aggregated.get('ERROR', []))}")
    print("=" * 70)


def main():
    parser = argparse.ArgumentParser(
        description="Monitor .log files and aggregate CRITICAL and ERROR entries."
    )
    parser.add_argument(
        "directory",
        help="Directory containing .log files",
    )

    args = parser.parse_args()

    try:
        log_files = find_log_files(args.directory)
    except ValueError as exc:
        parser.error(str(exc))

    if not log_files:
        print(f"No .log files found in: {args.directory}")
        return

    print(f"Monitoring {len(log_files)} log file(s)...")

    all_matches = []

    for filepath in log_files:
        matches = scan_file(filepath)
        all_matches.extend(matches)

        for match in matches:
            if match["severity"] == "CRITICAL":
                trigger_alert(match["line"])

    print_report(all_matches)


if __name__ == "__main__":
    main()