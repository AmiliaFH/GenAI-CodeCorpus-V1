#!/usr/bin/env python3.11
"""
log_processor.py — Scans a directory for .log files, extracts structured
fields via regex, and prints an aggregated summary report.

Usage:
    python3.11 log_processor.py <directory>
"""

import argparse
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class FileSummary:
    path: Path
    total_lines: int = 0
    matched_lines: int = 0
    level_counts: dict[str, int] = field(default_factory=lambda: defaultdict(int))


# ---------------------------------------------------------------------------
# Regex
# ---------------------------------------------------------------------------

# Matches lines like:
#   2024-03-15 12:34:56,789 ERROR   Some message here
#   2024-03-15T12:34:56.789 WARNING Another message
#   [2024-03-15 12:34:56] INFO  Yet another message
LOG_PATTERN = re.compile(
    r"""
    (?:\[)?                                    # optional opening bracket
    (?P<timestamp>
        \d{4}-\d{2}-\d{2}                     # date: YYYY-MM-DD
        [T\s]                                  # separator: T or space
        \d{2}:\d{2}:\d{2}                     # time: HH:MM:SS
        [,.\d]*                                # optional sub-seconds
    )
    (?:\])?                                    # optional closing bracket
    \s+
    (?P<level>TRACE|DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL|FATAL)
    \s+
    (?P<message>.+)
    """,
    re.VERBOSE | re.IGNORECASE,
)

# Canonical names so WARN → WARNING, FATAL → CRITICAL
LEVEL_ALIASES = {"WARN": "WARNING", "FATAL": "CRITICAL"}

LEVEL_ORDER = ["TRACE", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------

def find_log_files(directory: Path) -> list[Path]:
    """Return all .log files found recursively under *directory*."""
    files = sorted(directory.rglob("*.log"))
    return files


def parse_file(path: Path) -> FileSummary:
    """Read a single log file and return a populated FileSummary."""
    summary = FileSummary(path=path)

    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for raw_line in fh:
                summary.total_lines += 1
                line = raw_line.rstrip()
                match = LOG_PATTERN.search(line)
                if match:
                    summary.matched_lines += 1
                    raw_level = match.group("level").upper()
                    level = LEVEL_ALIASES.get(raw_level, raw_level)
                    summary.level_counts[level] += 1
    except OSError as exc:
        print(f"  [WARN] Could not read {path}: {exc}", file=sys.stderr)

    return summary


def aggregate(summaries: list[FileSummary]) -> dict[str, int]:
    """Sum level counts across all file summaries."""
    totals: dict[str, int] = defaultdict(int)
    for s in summaries:
        for level, count in s.level_counts.items():
            totals[level] += count
    return totals


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

# ANSI colour codes (degrade gracefully on non-TTY terminals)
COLOURS = {
    "TRACE":    "\033[90m",   # dark grey
    "DEBUG":    "\033[36m",   # cyan
    "INFO":     "\033[32m",   # green
    "WARNING":  "\033[33m",   # yellow
    "ERROR":    "\033[31m",   # red
    "CRITICAL": "\033[1;31m", # bold red
}
RESET = "\033[0m"


def colourise(level: str, text: str, use_colour: bool) -> str:
    if not use_colour:
        return text
    return f"{COLOURS.get(level, '')}{text}{RESET}"


def print_report(
    directory: Path,
    summaries: list[FileSummary],
    totals: dict[str, int],
    use_colour: bool,
) -> None:
    width = 60
    sep  = "─" * width
    sep2 = "═" * width

    print()
    print(sep2)
    print(f"  LOG ANALYSIS REPORT")
    print(f"  Directory : {directory.resolve()}")
    print(f"  Files     : {len(summaries)}")
    print(sep2)

    # --- Per-file breakdown ---
    if summaries:
        print("\n  PER-FILE BREAKDOWN\n")
        for s in summaries:
            matched_pct = (
                100.0 * s.matched_lines / s.total_lines if s.total_lines else 0.0
            )
            rel_path = s.path.relative_to(directory) if s.path.is_relative_to(directory) else s.path
            print(f"  {rel_path}")
            print(f"    Lines total  : {s.total_lines:>7,}")
            print(f"    Lines parsed : {s.matched_lines:>7,}  ({matched_pct:.1f}%)")
            if s.level_counts:
                counts_str = "  ".join(
                    colourise(lvl, f"{lvl}={s.level_counts[lvl]:,}", use_colour)
                    for lvl in LEVEL_ORDER
                    if s.level_counts.get(lvl, 0) > 0
                )
                print(f"    Levels       : {counts_str}")
            else:
                print("    Levels       : (no recognised log-level lines)")
            print()

    # --- Aggregate summary ---
    print(sep)
    print("  AGGREGATE COUNTS BY LOG LEVEL\n")

    if totals:
        grand_total = sum(totals.values())
        col_w = max(len(lvl) for lvl in totals) + 2

        for level in LEVEL_ORDER:
            count = totals.get(level, 0)
            if count == 0:
                continue
            bar_len = max(1, int(30 * count / grand_total))
            bar = "█" * bar_len
            label = colourise(level, f"{level:<{col_w}}", use_colour)
            print(f"  {label}  {count:>7,}  {bar}")

        print()
        print(f"  {'TOTAL':<{col_w}}  {grand_total:>7,}")
    else:
        print("  No recognised log-level lines found across all files.")

    print(sep2)
    print()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Process .log files in a directory and summarise error patterns.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Path to the directory containing .log files (searched recursively).",
    )
    parser.add_argument(
        "--no-colour",
        action="store_true",
        help="Disable ANSI colour output.",
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    directory: Path = args.directory

    if not directory.exists():
        print(f"Error: '{directory}' does not exist.", file=sys.stderr)
        return 1
    if not directory.is_dir():
        print(f"Error: '{directory}' is not a directory.", file=sys.stderr)
        return 1

    use_colour = sys.stdout.isatty() and not args.no_colour

    log_files = find_log_files(directory)
    if not log_files:
        print(f"No .log files found under '{directory}'.", file=sys.stderr)
        return 0

    print(f"Found {len(log_files)} .log file(s) — parsing…", file=sys.stderr)

    summaries = [parse_file(f) for f in log_files]
    totals    = aggregate(summaries)

    print_report(directory, summaries, totals, use_colour)
    return 0


if __name__ == "__main__":
    sys.exit(main())
